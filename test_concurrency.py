
import asyncio
import httpx

URL = "http://127.0.0.1:8000/analyze"

PAYLOAD = {
    "call_id": "CONCURRENT-001",
    "transcript": [
        {"speaker": "customer", "text": "Hello"},
        {"speaker": "agent", "text": "How can I help you?"}
    ]
}


async def send_request(client, number):
    try:
        response = await client.post(URL, json=PAYLOAD)
        return response.status_code
    except Exception as error:
        print(f"Request {number} failed: {error}")
        return None


async def main():
    async with httpx.AsyncClient(timeout=30) as client:
        tasks = [
            send_request(client, i)
            for i in range(10)
        ]

        results = await asyncio.gather(*tasks)

    print("\nConcurrency Test Results")
    print("------------------------")
    print("HTTP 200:", results.count(200))
    print("HTTP 409:", results.count(409))
    print("Other:", len([
        result for result in results
        if result not in (200, 409)
    ]))


asyncio.run(main())
