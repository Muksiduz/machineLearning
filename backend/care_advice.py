# Keys match the folder names (single "_" or "___", case-insensitive via get_care_advice).
CARE_ADVICE = {
    "Money_Plant_Healthy": [
        "Keep it in bright, indirect light.",
        "Water when the top inch of soil is dry.",
        "Wipe the leaves occasionally to remove dust.",
    ],
    "Money_Plant_Bacterial_wilt_disease": [
        "Isolate the plant from your other plants.",
        "Cut off and throw away affected leaves and stems. Do not compost them.",
        "Clean your scissors with alcohol after cutting.",
        "Water less, and keep water off the leaves.",
        "If the roots look soft or brown, repot in fresh, sterile soil.",
    ],
    "Money_Plant_Manganese_Toxicity": [
        "Flush the soil with plain water to wash out excess minerals.",
        "Stop fertilizing for a few weeks.",
        "Repot in fresh, well-draining soil if the problem continues.",
        "Avoid very acidic soil, since it makes manganese easier for the plant to absorb.",
    ],
    "Snake_Plant_Healthy": [
        "Give bright, indirect light. It tolerates low light too.",
        "Water only when the soil is fully dry.",
        "Make sure the pot has drainage holes.",
    ],
    "Snake_Plant_Anthracnose": [
        "Remove and discard the infected leaves.",
        "Water at the soil level, not over the leaves.",
        "Improve air circulation and avoid crowding.",
        "Use a fungicide if the spots keep spreading.",
    ],
    "Snake_Plant_Leaf_Withering": [
        "Check the soil: soggy soil points to overwatering, bone-dry soil to underwatering.",
        "Let the soil dry fully between waterings.",
        "Check the roots for rot (soft, brown, smelly) and trim any rotten parts.",
        "Make sure the pot drains well.",
    ],
    "Spider_Plant_Healthy": [
        "Give bright, indirect light.",
        "Keep the soil lightly moist, not soggy.",
        "Use filtered or rain water if your tap water is hard.",
    ],
    "Spider_Plant_Fungal_leaf_spot": [
        "Remove the spotted leaves.",
        "Water at the soil level and avoid misting the leaves.",
        "Improve air circulation around the plant.",
        "Use a fungicide if the spots keep spreading.",
    ],
    "Spider_Plant_Leaf_Tip_Necrosis": [
        "Switch to filtered or rain water. Chlorine and fluoride in tap water often cause brown tips.",
        "Flush the soil now and then to remove salt build-up.",
        "Raise the humidity if the air is dry.",
        "Trim the brown tips with clean scissors.",
    ],
}


def _normalize_key(label: str) -> str:
    return label.replace("___", "_").lower()


_NORMALIZED_ADVICE = {_normalize_key(k): v for k, v in CARE_ADVICE.items()}


def get_care_advice(label: str) -> list[str]:
    """Look up care advice regardless of '_' vs '___' or letter casing."""
    return _NORMALIZED_ADVICE.get(_normalize_key(label), [])