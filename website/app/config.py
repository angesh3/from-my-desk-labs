"""Global website settings."""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

APP_VERSION = "0.4.0"
APP_NAME = "from-my-desk"

PACKAGE_DIR = Path(__file__).resolve().parent


def _bool_env(name: str, default: bool = False) -> bool:
    raw = os.environ.get(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _source_repo_root() -> Path | None:
    """Return the git repo root when running from the source / editable layout."""
    if PACKAGE_DIR.name == "app" and PACKAGE_DIR.parent.name == "website":
        root = PACKAGE_DIR.parents[1]
        if (root / "website" / "catalog" / "labs.yaml").is_file():
            return root
    return None


def _default_website_template_dir() -> Path:
    root = _source_repo_root()
    if root is not None:
        return root / "website" / "app" / "templates"
    return PACKAGE_DIR / "templates"


def _default_website_static_dir() -> Path:
    root = _source_repo_root()
    if root is not None:
        return root / "website" / "app" / "static"
    return PACKAGE_DIR / "static"


def _default_catalog_path() -> Path:
    root = _source_repo_root()
    if root is not None:
        return root / "website" / "catalog" / "labs.yaml"
    return PACKAGE_DIR / "catalog" / "labs.yaml"


def _default_lab_static_dir() -> Path:
    root = _source_repo_root()
    if root is not None:
        return root / "labs" / "001-know-your-agent" / "static"
    return Path("/srv/labs/001-know-your-agent/static")


def _default_lab002_static_dir() -> Path:
    root = _source_repo_root()
    if root is not None:
        return root / "labs" / "002-delegated-authority" / "static"
    return Path("/srv/labs/002-delegated-authority/static")


def _default_policy_dir() -> Path:
    root = _source_repo_root()
    if root is not None:
        return root / "labs" / "001-know-your-agent" / "policies"
    return Path("/srv/labs/001-know-your-agent/policies")


def _default_lab002_data_dir() -> Path:
    root = _source_repo_root()
    if root is not None:
        return root / "labs" / "002-delegated-authority" / "examples"
    return Path("/srv/labs/002-delegated-authority/examples")


def _default_lab002_policy_dir() -> Path:
    root = _source_repo_root()
    if root is not None:
        return root / "labs" / "002-delegated-authority" / "policies"
    return Path("/srv/labs/002-delegated-authority/policies")


def _default_lab003_data_dir() -> Path:
    root = _source_repo_root()
    if root is not None:
        return root / "labs" / "003-agent-access-control" / "examples"
    return Path("/srv/labs/003-agent-access-control/examples")


def _default_lab003_policy_dir() -> Path:
    root = _source_repo_root()
    if root is not None:
        return root / "labs" / "003-agent-access-control" / "policies"
    return Path("/srv/labs/003-agent-access-control/policies")


def _default_lab003_static_dir() -> Path:
    root = _source_repo_root()
    if root is not None:
        return root / "labs" / "003-agent-access-control" / "static"
    return Path("/srv/labs/003-agent-access-control/static")


def _default_lab004_data_dir() -> Path:
    root = _source_repo_root()
    if root is not None:
        return root / "labs" / "004-agent-escalation-boundary" / "examples"
    return Path("/srv/labs/004-agent-escalation-boundary/examples")


def _default_lab004_policy_dir() -> Path:
    root = _source_repo_root()
    if root is not None:
        return root / "labs" / "004-agent-escalation-boundary" / "policies"
    return Path("/srv/labs/004-agent-escalation-boundary/policies")


def _default_lab004_static_dir() -> Path:
    root = _source_repo_root()
    if root is not None:
        return root / "labs" / "004-agent-escalation-boundary" / "static"
    return Path("/srv/labs/004-agent-escalation-boundary/static")


def _default_lab005_data_dir() -> Path:
    root = _source_repo_root()
    if root is not None:
        return root / "labs" / "005-verifiable-action-receipts" / "examples"
    return Path("/srv/labs/005-verifiable-action-receipts/examples")


def _default_lab005_policy_dir() -> Path:
    root = _source_repo_root()
    if root is not None:
        return root / "labs" / "005-verifiable-action-receipts" / "policies"
    return Path("/srv/labs/005-verifiable-action-receipts/policies")


def _default_lab005_static_dir() -> Path:
    root = _source_repo_root()
    if root is not None:
        return root / "labs" / "005-verifiable-action-receipts" / "static"
    return Path("/srv/labs/005-verifiable-action-receipts/static")


def _default_lab006_data_dir() -> Path:
    root = _source_repo_root()
    if root is not None:
        return root / "labs" / "006-agent-containment-boundary" / "examples"
    return Path("/srv/labs/006-agent-containment-boundary/examples")


def _default_lab006_policy_dir() -> Path:
    root = _source_repo_root()
    if root is not None:
        return root / "labs" / "006-agent-containment-boundary" / "policies"
    return Path("/srv/labs/006-agent-containment-boundary/policies")


def _default_lab006_static_dir() -> Path:
    root = _source_repo_root()
    if root is not None:
        return root / "labs" / "006-agent-containment-boundary" / "static"
    return Path("/srv/labs/006-agent-containment-boundary/static")


def _default_lab007_data_dir() -> Path:
    root = _source_repo_root()
    if root is not None:
        return root / "labs" / "007-containment-assurance" / "examples"
    return Path("/srv/labs/007-containment-assurance/examples")


def _default_lab007_policy_dir() -> Path:
    root = _source_repo_root()
    if root is not None:
        return root / "labs" / "007-containment-assurance" / "policies"
    return Path("/srv/labs/007-containment-assurance/policies")


def _default_lab007_static_dir() -> Path:
    root = _source_repo_root()
    if root is not None:
        return root / "labs" / "007-containment-assurance" / "static"
    return Path("/srv/labs/007-containment-assurance/static")


def _default_lab008_data_dir() -> Path:
    root = _source_repo_root()
    if root is not None:
        return root / "labs" / "008-agent-threat-model" / "examples"
    return Path("/srv/labs/008-agent-threat-model/examples")


def _default_lab008_policy_dir() -> Path:
    root = _source_repo_root()
    if root is not None:
        return root / "labs" / "008-agent-threat-model" / "policies"
    return Path("/srv/labs/008-agent-threat-model/policies")


def _default_lab008_static_dir() -> Path:
    root = _source_repo_root()
    if root is not None:
        return root / "labs" / "008-agent-threat-model" / "static"
    return Path("/srv/labs/008-agent-threat-model/static")


def _default_lab009_data_dir() -> Path:
    root = _source_repo_root()
    if root is not None:
        return root / "labs" / "009-five-minute-defense-clock" / "examples"
    return Path("/srv/labs/009-five-minute-defense-clock/examples")


def _default_lab009_policy_dir() -> Path:
    root = _source_repo_root()
    if root is not None:
        return root / "labs" / "009-five-minute-defense-clock" / "policies"
    return Path("/srv/labs/009-five-minute-defense-clock/policies")


def _default_lab009_static_dir() -> Path:
    root = _source_repo_root()
    if root is not None:
        return root / "labs" / "009-five-minute-defense-clock" / "static"
    return Path("/srv/labs/009-five-minute-defense-clock/static")


class Settings:
    def __init__(self) -> None:
        self.app_version = APP_VERSION
        self.website_template_dir = Path(
            os.environ.get("WEBSITE_TEMPLATE_DIR") or _default_website_template_dir()
        )
        self.website_static_dir = Path(
            os.environ.get("WEBSITE_STATIC_DIR") or _default_website_static_dir()
        )
        self.lab_static_dir = Path(
            os.environ.get("LAB_STATIC_DIR") or _default_lab_static_dir()
        )
        self.lab002_static_dir = Path(
            os.environ.get("LAB002_STATIC_DIR") or _default_lab002_static_dir()
        )
        self.catalog_path = Path(
            os.environ.get("CATALOG_PATH") or _default_catalog_path()
        )
        self.policy_dir = Path(
            os.environ.get("POLICY_DIR") or _default_policy_dir()
        )
        self.lab002_data_dir = Path(
            os.environ.get("LAB002_DATA_DIR") or _default_lab002_data_dir()
        )
        self.lab002_policy_dir = Path(
            os.environ.get("LAB002_POLICY_DIR") or _default_lab002_policy_dir()
        )
        self.lab003_data_dir = Path(
            os.environ.get("LAB003_DATA_DIR") or _default_lab003_data_dir()
        )
        self.lab003_policy_dir = Path(
            os.environ.get("LAB003_POLICY_DIR") or _default_lab003_policy_dir()
        )
        self.lab003_static_dir = Path(
            os.environ.get("LAB003_STATIC_DIR") or _default_lab003_static_dir()
        )
        self.lab004_data_dir = Path(
            os.environ.get("LAB004_DATA_DIR") or _default_lab004_data_dir()
        )
        self.lab004_policy_dir = Path(
            os.environ.get("LAB004_POLICY_DIR") or _default_lab004_policy_dir()
        )
        self.lab004_static_dir = Path(
            os.environ.get("LAB004_STATIC_DIR") or _default_lab004_static_dir()
        )
        self.lab005_data_dir = Path(
            os.environ.get("LAB005_DATA_DIR") or _default_lab005_data_dir()
        )
        self.lab005_policy_dir = Path(
            os.environ.get("LAB005_POLICY_DIR") or _default_lab005_policy_dir()
        )
        self.lab005_static_dir = Path(
            os.environ.get("LAB005_STATIC_DIR") or _default_lab005_static_dir()
        )
        self.lab006_data_dir = Path(
            os.environ.get("LAB006_DATA_DIR") or _default_lab006_data_dir()
        )
        self.lab006_policy_dir = Path(
            os.environ.get("LAB006_POLICY_DIR") or _default_lab006_policy_dir()
        )
        self.lab006_static_dir = Path(
            os.environ.get("LAB006_STATIC_DIR") or _default_lab006_static_dir()
        )
        self.lab007_data_dir = Path(
            os.environ.get("LAB007_DATA_DIR") or _default_lab007_data_dir()
        )
        self.lab007_policy_dir = Path(
            os.environ.get("LAB007_POLICY_DIR") or _default_lab007_policy_dir()
        )
        self.lab007_static_dir = Path(
            os.environ.get("LAB007_STATIC_DIR") or _default_lab007_static_dir()
        )
        self.lab008_data_dir = Path(
            os.environ.get("LAB008_DATA_DIR") or _default_lab008_data_dir()
        )
        self.lab008_policy_dir = Path(
            os.environ.get("LAB008_POLICY_DIR") or _default_lab008_policy_dir()
        )
        self.lab008_static_dir = Path(
            os.environ.get("LAB008_STATIC_DIR") or _default_lab008_static_dir()
        )
        self.lab009_data_dir = Path(
            os.environ.get("LAB009_DATA_DIR") or _default_lab009_data_dir()
        )
        self.lab009_policy_dir = Path(
            os.environ.get("LAB009_POLICY_DIR") or _default_lab009_policy_dir()
        )
        self.lab009_static_dir = Path(
            os.environ.get("LAB009_STATIC_DIR") or _default_lab009_static_dir()
        )
        self.port = int(os.environ.get("PORT", "8080"))
        self.registry_mode = os.environ.get("REGISTRY_PUBLIC", "sanitized").strip().lower()
        self.github_url = os.environ.get(
            "PUBLIC_GITHUB_URL",
            "https://github.com/angesh3/from-my-desk-labs",
        )
        self.newsletter_url = os.environ.get(
            "PUBLIC_NEWSLETTER_URL",
            "https://www.linkedin.com/newsletters/from-my-desk-7492634647890341890/",
        )
        self.public_base_url = os.environ.get("PUBLIC_BASE_URL", "").rstrip("/")
        self.posthog_enabled = _bool_env("POSTHOG_ENABLED", False)
        # POSTHOG_KEY is the public client project token, not a Personal API key.
        self.posthog_key = (
            os.environ.get("POSTHOG_KEY", "").strip()
            or os.environ.get("POSTHOG_PROJECT_TOKEN", "").strip()
        )
        self.posthog_host = os.environ.get(
            "POSTHOG_HOST", "https://us.i.posthog.com"
        ).rstrip("/")
        self.rate_limit_per_minute = int(os.environ.get("RATE_LIMIT_PER_MINUTE", "60"))


REQUIRED_TEMPLATE_FILES = (
    "base.html",
    "home.html",
    "labs.html",
    "lab.html",
    "lab002.html",
    "lab003.html",
    "lab004.html",
    "lab005.html",
    "lab006.html",
    "lab007.html",
    "lab008.html",
    "lab009.html",
)
REQUIRED_GLOBAL_STATIC_FILES = (
    "css/styles.css",
    "js/site.js",
    "brand/from-my-desk-logo.webp",
    "brand/favicon.png",
)
REQUIRED_LAB_STATIC_FILES = (
    "architecture.svg",
    "know-your-agent-trust-workflow.gif",
)
REQUIRED_LAB002_STATIC_FILES = (
    "delegated-authority-workflow.svg",
    "system-architecture.svg",
    "evaluation-flow.svg",
    "fallback-flow.svg",
    "revocation-flow.svg",
    "lab.js",
)
REQUIRED_POLICY_FILES = ("desk-policy.yaml", "agent-registry.yaml")
REQUIRED_LAB002_POLICY_FILES = (
    "delegation-policy.yaml",
    "posture-policy.yaml",
    "fallback-policy.yaml",
)
REQUIRED_LAB002_DATA_FILES = (
    "agents.yaml",
    "profiles.yaml",
    "posture.yaml",
    "delegations.yaml",
    "scenarios.yaml",
)
REQUIRED_LAB003_POLICY_FILES = ("access-policy.yaml",)
REQUIRED_LAB003_DATA_FILES = REQUIRED_LAB002_DATA_FILES
REQUIRED_LAB003_STATIC_FILES = (
    "lab.js",
    "nac-comparison.svg",
    "live-authority-evaluation.svg",
    "management-plane.svg",
    "restricted-mode.svg",
    "reevaluation-change.svg",
)
REQUIRED_LAB004_POLICY_FILES = ("escalation-policy.yaml",)
REQUIRED_LAB004_DATA_FILES = ("presets.yaml",)
REQUIRED_LAB004_STATIC_FILES = (
    "lab.js",
    "escalation-boundary.svg",
)
REQUIRED_LAB005_POLICY_FILES = ("receipt-policy.yaml",)
REQUIRED_LAB005_DATA_FILES = ("presets.yaml",)
REQUIRED_LAB005_STATIC_FILES = (
    "lab.js",
    "receipt-chain.svg",
)
REQUIRED_LAB006_POLICY_FILES = ("containment-policy.yaml",)
REQUIRED_LAB006_DATA_FILES = ("presets.yaml",)
REQUIRED_LAB006_STATIC_FILES = (
    "lab.js",
    "control-plane.svg",
)
REQUIRED_LAB007_POLICY_FILES = ("assurance-policy.yaml",)
REQUIRED_LAB007_DATA_FILES = ("presets.yaml",)
REQUIRED_LAB007_STATIC_FILES = (
    "lab.js",
    "assurance-boundary.svg",
)
REQUIRED_LAB008_POLICY_FILES = ("threat-model-policy.yaml",)
REQUIRED_LAB008_DATA_FILES = ("presets.yaml",)
REQUIRED_LAB008_STATIC_FILES = (
    "lab.js",
    "agent-threat-model.svg",
    "agent-system-architecture.svg",
    "agent-data-flow.svg",
)
REQUIRED_LAB009_POLICY_FILES = ("defense-clock-policy.yaml",)
REQUIRED_LAB009_DATA_FILES = ("presets.yaml",)
REQUIRED_LAB009_STATIC_FILES = ("lab.js",)


class ResourceConfigError(RuntimeError):
    """Raised when a required production resource path is missing."""


def validate_runtime_resources(settings: Settings) -> None:
    """Fail startup if templates, static assets, catalog, or policies are missing."""
    missing: list[str] = []

    for name in REQUIRED_TEMPLATE_FILES:
        path = settings.website_template_dir / name
        if not path.is_file():
            missing.append(f"template:{name}")

    for rel in REQUIRED_GLOBAL_STATIC_FILES:
        path = settings.website_static_dir / rel
        if not path.is_file():
            missing.append(f"static:{rel}")

    for rel in REQUIRED_LAB_STATIC_FILES:
        path = settings.lab_static_dir / rel
        if not path.is_file():
            missing.append(f"lab_static:{rel}")

    for rel in REQUIRED_LAB002_STATIC_FILES:
        path = settings.lab002_static_dir / rel
        if not path.is_file():
            missing.append(f"lab002_static:{rel}")

    for rel in REQUIRED_LAB003_STATIC_FILES:
        path = settings.lab003_static_dir / rel
        if not path.is_file():
            missing.append(f"lab003_static:{rel}")

    for rel in REQUIRED_LAB004_STATIC_FILES:
        path = settings.lab004_static_dir / rel
        if not path.is_file():
            missing.append(f"lab004_static:{rel}")

    for rel in REQUIRED_LAB005_STATIC_FILES:
        path = settings.lab005_static_dir / rel
        if not path.is_file():
            missing.append(f"lab005_static:{rel}")

    for rel in REQUIRED_LAB006_STATIC_FILES:
        path = settings.lab006_static_dir / rel
        if not path.is_file():
            missing.append(f"lab006_static:{rel}")

    for rel in REQUIRED_LAB007_STATIC_FILES:
        path = settings.lab007_static_dir / rel
        if not path.is_file():
            missing.append(f"lab007_static:{rel}")

    for rel in REQUIRED_LAB008_STATIC_FILES:
        path = settings.lab008_static_dir / rel
        if not path.is_file():
            missing.append(f"lab008_static:{rel}")

    for rel in REQUIRED_LAB009_STATIC_FILES:
        path = settings.lab009_static_dir / rel
        if not path.is_file():
            missing.append(f"lab009_static:{rel}")

    if not settings.catalog_path.is_file():
        missing.append("catalog:labs.yaml")

    for name in REQUIRED_POLICY_FILES:
        path = settings.policy_dir / name
        if not path.is_file():
            missing.append(f"policy:{name}")

    for name in REQUIRED_LAB002_POLICY_FILES:
        path = settings.lab002_policy_dir / name
        if not path.is_file():
            missing.append(f"lab002_policy:{name}")

    for name in REQUIRED_LAB002_DATA_FILES:
        path = settings.lab002_data_dir / name
        if not path.is_file():
            missing.append(f"lab002_data:{name}")

    for name in REQUIRED_LAB003_POLICY_FILES:
        path = settings.lab003_policy_dir / name
        if not path.is_file():
            missing.append(f"lab003_policy:{name}")

    for name in REQUIRED_LAB003_DATA_FILES:
        path = settings.lab003_data_dir / name
        if not path.is_file():
            missing.append(f"lab003_data:{name}")

    for name in REQUIRED_LAB004_POLICY_FILES:
        path = settings.lab004_policy_dir / name
        if not path.is_file():
            missing.append(f"lab004_policy:{name}")

    for name in REQUIRED_LAB004_DATA_FILES:
        path = settings.lab004_data_dir / name
        if not path.is_file():
            missing.append(f"lab004_data:{name}")

    for name in REQUIRED_LAB005_POLICY_FILES:
        path = settings.lab005_policy_dir / name
        if not path.is_file():
            missing.append(f"lab005_policy:{name}")

    for name in REQUIRED_LAB005_DATA_FILES:
        path = settings.lab005_data_dir / name
        if not path.is_file():
            missing.append(f"lab005_data:{name}")

    for name in REQUIRED_LAB006_POLICY_FILES:
        path = settings.lab006_policy_dir / name
        if not path.is_file():
            missing.append(f"lab006_policy:{name}")

    for name in REQUIRED_LAB006_DATA_FILES:
        path = settings.lab006_data_dir / name
        if not path.is_file():
            missing.append(f"lab006_data:{name}")

    for name in REQUIRED_LAB007_POLICY_FILES:
        path = settings.lab007_policy_dir / name
        if not path.is_file():
            missing.append(f"lab007_policy:{name}")

    for name in REQUIRED_LAB007_DATA_FILES:
        path = settings.lab007_data_dir / name
        if not path.is_file():
            missing.append(f"lab007_data:{name}")

    for name in REQUIRED_LAB008_POLICY_FILES:
        path = settings.lab008_policy_dir / name
        if not path.is_file():
            missing.append(f"lab008_policy:{name}")

    for name in REQUIRED_LAB008_DATA_FILES:
        path = settings.lab008_data_dir / name
        if not path.is_file():
            missing.append(f"lab008_data:{name}")

    for name in REQUIRED_LAB009_POLICY_FILES:
        path = settings.lab009_policy_dir / name
        if not path.is_file():
            missing.append(f"lab009_policy:{name}")

    for name in REQUIRED_LAB009_DATA_FILES:
        path = settings.lab009_data_dir / name
        if not path.is_file():
            missing.append(f"lab009_data:{name}")

    if missing:
        raise ResourceConfigError(
            "Refusing to start: required website resources are missing: "
            + ", ".join(missing)
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


def reset_settings_cache() -> None:
    get_settings.cache_clear()
