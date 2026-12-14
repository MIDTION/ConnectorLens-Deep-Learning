from enum import Enum


class ModelId(str, Enum):
    SIMPLE_CNN = "simple-cnn"
    MOBILE_NET = "mobilenet-v3-small"


MODEL_NAMES = {
    ModelId.SIMPLE_CNN: "Simple CNN",
    ModelId.MOBILE_NET: "MobileNetV3Small",
}
ATTRIBUTE_LABELS = {
    "flat_oval": "ทรงรีแบน",
    "vertical_symmetry": "สมมาตรบน–ล่าง",
    "hollow_tip": "ปลายหัวเป็นช่อง",
    "exposed_contacts": "หน้าสัมผัสอยู่ด้านนอก",
    "tapered_shell": "ขอบเปลือกหัวเสียบด้านหนึ่งสอบเข้า",
    "rectangular_shell": "เปลือกหัวเสียบทรงสี่เหลี่ยมผืนผ้า",
}
RULES = {
    "USB-C": ({"flat_oval", "vertical_symmetry", "hollow_tip"}, set()),
    "Lightning": ({"exposed_contacts", "vertical_symmetry"}, {"hollow_tip"}),
    "Micro-USB (Micro-B)": ({"tapered_shell", "hollow_tip"}, {"vertical_symmetry"}),
    "USB-A": ({"rectangular_shell", "hollow_tip"}, {"flat_oval", "tapered_shell"}),
}
CONNECTOR_CLASSES = tuple(RULES)
PRESENT_THRESHOLD = 0.75
ABSENT_THRESHOLD = 0.25


def summarize(scores: dict[str, float]) -> str | None:
    confirmed = []
    possible = []
    for connector, (required, excluded) in RULES.items():
        if any(scores[key] <= ABSENT_THRESHOLD for key in required):
            continue
        if any(scores[key] >= PRESENT_THRESHOLD for key in excluded):
            continue
        possible.append(connector)
        if all(scores[key] >= PRESENT_THRESHOLD for key in required) and all(
            scores[key] <= ABSENT_THRESHOLD for key in excluded
        ):
            confirmed.append(connector)
    return confirmed[0] if len(possible) == 1 and confirmed else None
