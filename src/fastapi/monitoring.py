import json
import time
from datetime import UTC, datetime
from pathlib import Path

import matplotlib.pyplot as plt
import requests


def collect_metrics(
    base_url="http://127.0.0.1:8000", samples=20, interval=0.25, output_dir="logs"
):
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    records = []
    for _ in range(samples):
        response = requests.get(f"{base_url}/metrics", timeout=5)
        response.raise_for_status()
        item = response.json()
        item["timestamp"] = datetime.now(UTC).isoformat()
        records.append(item)
        print(
            f"[{item['timestamp']}] active={item.get('active_version')} "
            f"total={item.get('requests_total', 0)} "
            f"success={item.get('requests_success', 0)} "
            f"failed={item.get('requests_failed', 0)}"
        )
        time.sleep(interval)

    (output / "monitoring_metrics.json").write_text(
        json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    totals = [x.get("requests_total", 0) for x in records]
    successes = [x.get("requests_success", 0) for x in records]
    plt.figure(figsize=(9, 4))
    plt.plot(totals, label="Всего запросов")
    plt.plot(successes, label="Успешные запросы")
    plt.xlabel("Номер измерения")
    plt.ylabel("Количество")
    plt.title("Мониторинг сервиса")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(output / "monitoring.png", dpi=150)
    plt.show()
    return records
