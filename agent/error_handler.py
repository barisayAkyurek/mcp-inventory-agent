import asyncio
import json

from jsonschema import ValidationError, validate


def safe_error(exc):
    if isinstance(exc, BaseExceptionGroup) and exc.exceptions:
        return safe_error(exc.exceptions[0])

    status = getattr(exc, "status_code", None)

    if status in (401, 403):
        return "API anahtari veya erisim yetkisi hatasi."

    if status == 404:
        return "LLM modeli veya API adresi bulunamadi."

    if status == 429:
        return "API kullanim kotasi veya hiz siniri asildi."

    if isinstance(exc, TimeoutError):
        return "Islem zaman asimina ugradi."

    if isinstance(status, int) and status >= 500:
        return "API sunucusunda gecici bir hata olustu."

    return f"Islem tamamlanamadi ({type(exc).__name__})."


async def execute_tool(session, call, tool_schemas):
    name = call.function.name
    arguments = None

    try:
        if name not in tool_schemas:
            return arguments, {
                "isError": True,
                "error": "Bu arac kullanima kapali."
            }

        arguments = json.loads(call.function.arguments)

        validate(
            instance=arguments,
            schema=tool_schemas[name]
        )

        if not isinstance(arguments, dict):
            raise ValueError("Parametreler nesne olmali.")

        result = await asyncio.wait_for(
            session.call_tool(name, arguments=arguments),
            timeout=20
        )

        return arguments, result.model_dump(
            mode="json",
            by_alias=True,
            exclude_none=True
        )

    except (json.JSONDecodeError, ValidationError, ValueError):
        return arguments, {
            "isError": True,
            "error": "Arac parametreleri gecersiz."
        }

    except Exception as exc:
        return arguments, {
            "isError": True,
            "error": safe_error(exc)
        }