import asyncio
import json

from agent.mcp_client import connect_mcp
from agent.tool_adapter import discover_tools
from agent.llm_provider import ask_llm
from agent.prompts import SYSTEM_PROMPT
from agent.state import AgentState
from agent.error_handler import execute_tool, safe_error
from agent.approval import (
    APPROVAL_RULES,
    make_pending_order,
    plan_summary,
    confirm_order
)

MAX_ITERATIONS = 10


def finish(state, answer, status):
    state.task_status = status

    state.messages.append({
        "role": "assistant",
        "content": answer
    })

    return answer


def record_tool(state, name, arguments, observation):
    print("Secilen arac:", name)
    print("Parametreler:", arguments)
    print("Arac sonucu:", observation)

    if observation.get("isError"):
        state.errors.append(f"{name}: {observation}")

    state.tool_history.append({
        "turn": state.turn_count,
        "iteration": state.iteration_count,
        "tool": name,
        "arguments": arguments,
        "result": observation
    })


async def run_agent(user_message, state=None):
    if state is None:
        state = AgentState()

    if not state.messages:
        state.messages.append({
            "role": "system",
            "content": SYSTEM_PROMPT + APPROVAL_RULES
        })

    state.start_turn(user_message)
    turn_start = len(state.messages)

    command = user_message.strip().casefold().replace("\u0307", "")

    # Onay ve iptal komutlari LLM'den bagimsiz calisir.
    if command == "iptal":
        had_plan = state.pending_order is not None
        state.pending_order = None

        return finish(
            state,
            "Siparis plani iptal edildi."
            if had_plan else "Onay bekleyen plan yok.",
            "cancelled" if had_plan else "completed"
        )

    if command == "onayla" and state.pending_order is None:
        return finish(
            state,
            "Onay bekleyen siparis plani yok.",
            "completed"
        )

    # Yeni bir istek eski onayi gecersiz kilar.
    if command != "onayla":
        state.pending_order = None

    try:
        async with connect_mcp() as session:

            if command == "onayla":
                plan = state.pending_order
                state.pending_order = None
                state.iteration_count = 1

                async def approved_call(name, arguments):
                    try:
                        result = await asyncio.wait_for(
                            session.call_tool(
                                name,
                                arguments=arguments
                            ),
                            timeout=20
                        )

                        observation = result.model_dump(
                            mode="json",
                            by_alias=True,
                            exclude_none=True
                        )

                    except Exception as exc:
                        observation = {
                            "isError": True,
                            "error": safe_error(exc)
                        }

                    record_tool(
                        state,
                        name,
                        arguments,
                        observation
                    )

                    return observation

                answer, status = await confirm_order(
                    plan,
                    approved_call
                )

                return finish(state, answer, status)

            tools = await discover_tools(session)

            tools = [
                tool for tool in tools
                if tool["name"] != "create_order"
            ]

            tool_schemas = {
                tool["name"]: tool["parameters"]
                for tool in tools
            }

            for iteration in range(1, MAX_ITERATIONS + 1):

                state.iteration_count = iteration

                print(f"\n--- Iterasyon {iteration} ---")

                response = await asyncio.wait_for(
                    ask_llm(state.messages, tools),
                    timeout=60
                )

                state.messages.append(
                    response.model_dump(
                        mode="json",
                        exclude_none=True
                    )
                )

                if not response.tool_calls:
                    state.task_status = "completed"

                    return response.content or "Model yanit vermedi."

                valid_plans = []

                for call in response.tool_calls:

                    name = call.function.name

                    arguments, observation = await execute_tool(
                        session,
                        call,
                        tool_schemas
                    )

                    record_tool(
                        state,
                        name,
                        arguments,
                        observation
                    )

                    state.messages.append({
                        "role": "tool",
                        "tool_call_id": call.id,
                        "content": json.dumps(
                            observation,
                            ensure_ascii=False
                        )
                    })

                    if name == "validate_order_plan":

                        plan = make_pending_order(
                            arguments,
                            observation
                        )

                        if plan is not None:
                            valid_plans.append(plan)

                if len(valid_plans) == 1:
                    state.pending_order = valid_plans[0]

                    return finish(
                        state,
                        plan_summary(state.pending_order),
                        "awaiting_approval"
                    )

                if len(valid_plans) > 1:
                    return finish(
                        state,
                        "Birden fazla gecerli plan var. "
                        "Lutfen tercih ettiginiz tedarikciyi belirtin.",
                        "completed"
                    )

        return finish(
            state,
            "Maksimum iterasyon sayisina ulasildi.",
            "iteration_limit"
        )

    except Exception as exc:

        message = safe_error(exc)
        state.errors.append(message)
        state.pending_order = None

        del state.messages[turn_start:]

        if command == "onayla":
            message += (
                " Siparis kaydini kontrol etmeden tekrar onaylamayin."
            )

        return finish(state, message, "error")


async def main():
    state = AgentState()

    while True:

        user_message = input(
            "\nKullanici (cikis: exit): "
        ).strip()

        if user_message.lower() == "exit":
            break

        if not user_message:
            continue

        answer = await run_agent(user_message, state)

        print("\nAgent:", answer)
        print("Konusma turu:", state.turn_count)
        print("Toplam arac cagrisi:", len(state.tool_history))
        print("Toplam hata:", len(state.errors))
        print("Durum:", state.task_status)


if __name__ == "__main__":
    asyncio.run(main())