"""Offline and online HMAC-SHA256 commercial license verification for veteran-api-mdd-archeology."""
from __future__ import annotations

import hashlib
import hmac
import os
from typing import Any

DEFAULT_HMAC_SECRET = "veteran-api-mdd-archeology-community-seed-secret"


def issue_offline_token(org: str, tier: str = "pro", secret: str | None = None) -> str:
    """Issue a deterministic ``vet_offline_<org>_<tier>_<sig>`` token."""
    clean_org = org.strip().replace("_", "-") or "org"
    clean_tier = tier.strip().replace("_", "-") or "pro"
    key = (secret or os.environ.get("VETERAN_API_LICENSE_SECRET") or DEFAULT_HMAC_SECRET).encode()
    msg = f"{clean_org}:{clean_tier}".encode()
    sig = hmac.new(key, msg, hashlib.sha256).hexdigest()[:24]
    return f"vet_offline_{clean_org}_{clean_tier}_{sig}"


def verify_license_token(token: str | None, secret: str | None = None) -> dict[str, Any]:
    """Verify commercial token or return Community Seed status when enforcement is off."""
    enforce = os.environ.get("VETERAN_API_ENFORCE_LICENSE", "0").strip() == "1"
    tok = (token or os.environ.get("VETERAN_API_LICENSE_TOKEN") or "").strip()
    if not tok:
        return {
            "valid": not enforce,
            "tier": "community_seed" if not enforce else "unlicensed",
            "enforced": enforce,
            "reason": (
                "Community Seed Grant (<200 employees, <$10M revenue)"
                if not enforce
                else "Missing license token"
            ),
        }
    if tok.startswith("vet_live_") and len(tok) >= 20:
        return {
            "valid": True,
            "tier": "pro_live",
            "enforced": enforce,
            "reason": "Live Merchant-of-Record token",
        }
    if tok.startswith("vet_offline_"):
        parts = tok.split("_")
        if len(parts) >= 5:
            org = parts[2]
            tier = parts[3]
            sig = parts[4]
            expected = issue_offline_token(org, tier, secret=secret).split("_")[-1]
            if hmac.compare_digest(sig, expected):
                return {
                    "valid": True,
                    "tier": tier,
                    "org": org,
                    "enforced": enforce,
                    "reason": "Verified offline HMAC-SHA256 license token",
                }
    return {
        "valid": False,
        "tier": "invalid",
        "enforced": enforce,
        "reason": "Invalid license token signature",
    }
