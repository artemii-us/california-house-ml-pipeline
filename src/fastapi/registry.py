import hashlib
import json
import threading
from pathlib import Path

import joblib


class ModelRegistry:
    def __init__(self, registry_path: Path):
        self.path = Path(registry_path)
        self.lock = threading.RLock()
        self.models = {}
        self.data = {"active_version": None, "previous_version": None, "versions": []}
        if self.path.exists():
            self.data = json.loads(self.path.read_text(encoding="utf-8"))
        self._load_registered_models()

    @staticmethod
    def sha256(path: Path) -> str:
        digest = hashlib.sha256()
        with Path(path).open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        return digest.hexdigest()

    def _save(self):
        temp = self.path.with_suffix(".tmp")
        temp.write_text(
            json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        temp.replace(self.path)

    def _load_registered_models(self):
        with self.lock:
            for item in self.data["versions"]:
                path = Path(item["path"])
                if not path.is_absolute():
                    path = self.path.parent / path
                if not path.exists():
                    continue
                actual_hash = self.sha256(path)
                if actual_hash != item["sha256"]:
                    raise ValueError(f"Hash mismatch for {item['version']}")
                self.models[item["version"]] = joblib.load(path)

    def register(
        self, version: str, model_path: Path, metrics: dict, status="готовится"
    ):
        model_path = Path(model_path).resolve()
        if not model_path.exists():
            raise FileNotFoundError(model_path)
        digest = self.sha256(model_path)
        model = joblib.load(model_path)
        with self.lock:
            if any(x["version"] == version for x in self.data["versions"]):
                raise ValueError(f"Version already exists: {version}")
            self.models[version] = model
            self.data["versions"].append(
                {
                    "version": version,
                    "path": str(model_path.relative_to(self.path.parent.resolve())),
                    "sha256": digest,
                    "metrics": metrics,
                    "status": status,
                    "history": [
                        {"status": status, "reason": "Версия зарегистрирована"}
                    ],
                }
            )
            self._save()

    def predict(self, values):
        with self.lock:
            version = self.data["active_version"]
            if version is None or version not in self.models:
                raise RuntimeError("No active model")
            model = self.models[version]
        result = float(model.predict([values])[0])
        return result, version

    def promote(self, version: str):
        with self.lock:
            item = self._find(version)
            if version not in self.models:
                raise ValueError("Model is not loaded")
            old = self.data["active_version"]
            if old and old != version:
                old_item = self._find(old)
                old_item["status"] = "снята"
                old_item["history"].append(
                    {"status": "снята", "reason": f"Заменена версией {version}"}
                )
            item["status"] = "рабочая"
            item["history"].append(
                {"status": "рабочая", "reason": "Продвижение в активную версию"}
            )
            self.data["previous_version"] = old
            self.data["active_version"] = version
            self._save()

    def rollback(self):
        with self.lock:
            version = self.data.get("previous_version")
            if not version or version not in self.models:
                raise ValueError("No previous version available")
            current = self.data["active_version"]
            if current:
                current_item = self._find(current)
                current_item["status"] = "пробная"
                current_item["history"].append(
                    {"status": "пробная", "reason": "Откат на предыдущую версию"}
                )
            old_item = self._find(version)
            old_item["status"] = "рабочая"
            old_item["history"].append(
                {"status": "рабочая", "reason": f"Откат с версии {current}"}
            )
            self.data["active_version"] = version
            self.data["previous_version"] = current
            self._save()
            return version

    def list_models(self):
        with self.lock:
            return self.data["versions"].copy()

    def active_version(self):
        with self.lock:
            return self.data["active_version"]

    def _find(self, version):
        for item in self.data["versions"]:
            if item["version"] == version:
                return item
        raise ValueError(f"Unknown model version: {version}")
