
import time
import statistics

from src.engine.analyzer import VoiceSafetyAnalyzer

analyzer = VoiceSafetyAnalyzer()

ITERATIONS = 2000

def create_transcript(message_count):
    transcript = []

    for i in range(message_count):
        speaker = "customer" if i % 2 == 0 else "agent"

        transcript.append({
            "speaker": speaker,
            "text": (
                "Hello, I need help with my account."
                if speaker == "customer"
                else "Certainly, I can help you with that."
            )
        })

    return transcript


def benchmark(message_count):
    transcript = create_transcript(message_count)
    durations = []

    for _ in range(ITERATIONS):
        start = time.perf_counter()
        analyzer.analyze(transcript)
        end = time.perf_counter()

        durations.append((end - start) * 1000)

    durations.sort()

    avg = statistics.mean(durations)
    p95 = durations[int(0.95 * (len(durations) - 1))]
    throughput = 1000 / avg

    print(
        f"{message_count:>6} messages | "
        f"Average: {avg:.4f} ms | "
        f"P95: {p95:.4f} ms | "
        f"Throughput: {throughput:.2f}/sec"
    )


print("===== TRANSCRIPT SIZE BENCHMARK =====")

for size in [6, 50, 100, 500, 1000]:
    benchmark(size)
