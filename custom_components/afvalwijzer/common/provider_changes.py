"""Which providers were replaced or split up, and which municipalities left one.

The config flow, the repairs and the collectors all take these rules from here.
"""

from __future__ import annotations

# Providers that were split up, with their successors and the start of the postal
# codes each successor serves. The postal code only preselects a successor.
SPLIT_PROVIDERS = {
    "middelburg-vlissingen": {
        "middelburg": ("433", "434"),
        "vlissingen": ("438",),
    },
}

# Providers that were replaced by another one, or are a second name for it. They are
# not offered any more; existing entries keep working and get a repair to switch.
DEPRECATED_PROVIDERS = {
    "afvalstoffendienstkalender": "afvalstoffendienst",
    "berkelland": "twentemilieu",
    "suez": "prezero",
    "westland": "hvc",
}

# Kept for existing entries, but not offered for new ones.
NOT_OFFERED = frozenset({*SPLIT_PROVIDERS, *DEPRECATED_PROVIDERS})

# Municipalities that left a provider on 2027-01-01, with their new provider and 4-digit
# postal codes (from PDOK). The provider they left still serves others. Altena has no
# provider name of its own; breda uses the same Burgerportaal organisation.
_MOVED_MUNICIPALITIES: dict[str, dict[str, tuple[str, str]]] = {
    "afvalstoffendienst": {
        "Oisterwijk": ("oisterwijk", "5059 5061 5062 5063 5066 5076"),
    },
    "mijnafvalwijzer": {
        "Altena": (
            "breda",
            (
                "4251 4254 4255 4261 4264 4265 4266 4267 4268 4269 4271 4273 "
                "4281 4283 4284 4285 4286 4287 4288"
            ),
        ),
        "Best": (
            "best",
            "5681 5682 5683 5684 5685",
        ),
        "Borger-Odoorn": (
            "areareiniging",
            (
                "7871 7872 7873 7874 7875 7876 7877 9521 9523 9524 9525 9526 "
                "9527 9528 9531 9533 9534 9535 9536 9537 9564 9571 9573 9574"
            ),
        ),
        "De Bilt": (
            "rova",
            "3615 3721 3722 3723 3731 3732 3737 3738 3739",
        ),
        "De Ronde Venen": (
            "cyclus",
            "1391 1396 1426 1427 3641 3642 3643 3645 3646 3648",
        ),
        "Houten": (
            "rmn",
            "3991 3992 3993 3994 3995 3997 3998 3999",
        ),
        "Leiden": (
            "leiden",
            (
                "2311 2312 2313 2314 2315 2316 2317 2318 2321 2322 2323 2324 "
                "2331 2332 2333 2334"
            ),
        ),
        "Leusden": (
            "rova",
            "3791 3831 3832 3833 3834 3835",
        ),
        "Oosterhout": (
            "afvalinzicht",
            "4849 4901 4902 4903 4904 4905 4906 4907 4908 4909 4911",
        ),
        "Stichtse Vecht": (
            "cyclus",
            (
                "1393 3601 3602 3603 3604 3605 3606 3607 3608 3611 3612 3621 "
                "3626 3628 3631 3632 3633 3634"
            ),
        ),
        "Utrechtse Heuvelrug": (
            "acv",
            "3941 3951 3953 3956 3958 3959 3971 3972",
        ),
        "Wijk bij Duurstede": (
            "acv",
            "3945 3947 3961 3962",
        ),
    },
}

_NEW_PROVIDERS = {
    provider: {
        digits: new_provider
        for new_provider, postal_codes in municipalities.values()
        for digits in postal_codes.split()
    }
    for provider, municipalities in _MOVED_MUNICIPALITIES.items()
}

# These collectors report it when they no longer know an address, which raises a repair
# of its own. Until then the schedule still works, so there is nothing to repair.
_REPORTS_UNKNOWN_ADDRESS = frozenset({"mijnafvalwijzer"})

# Except for these new providers: the old one still returns an outdated schedule for the
# municipality, so waiting would show wrong dates.
_OLD_SCHEDULE_IS_OUTDATED = frozenset({"afvalinzicht"})


def suggest_new_provider(provider: str, postal_code: str) -> str | None:
    """Return the provider that the municipality left this one for, if known."""
    provider = DEPRECATED_PROVIDERS.get(provider, provider)
    return _NEW_PROVIDERS.get(provider, {}).get(postal_code.strip()[:4])


def replacement_for(provider: str, postal_code: str) -> str | None:
    """Return the provider to switch to right away, if this one is outdated."""
    new_provider = suggest_new_provider(provider, postal_code)
    if (
        provider in _REPORTS_UNKNOWN_ADDRESS
        and new_provider not in _OLD_SCHEDULE_IS_OUTDATED
    ):
        return None
    return new_provider or DEPRECATED_PROVIDERS.get(provider)
