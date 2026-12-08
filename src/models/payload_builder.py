import json
import random
import string
from datetime import datetime, timedelta
from enum import Enum


class PayloadType(Enum):
    SERVICE_REVIEW = "serviceReview"
    SERVICE_AND_PRODUCT_REVIEW = "serviceAndProductReview"
    SERVICE_AND_PRODUCT_REVIEW_SKU = "serviceAndProductReviewWithFollowUp"

# Fields that make up a single product entry in the payload
PRODUCT_FIELDS = [
    "productUrl", "imageUrl", "name", "sku", "gtin", "mpn",
    "brand", "productCategoryGoogleId",
]

# Fields auto-enabled when switching to each invitation type
AUTO_ENABLED_FIELDS = {
    PayloadType.SERVICE_REVIEW: [],
    PayloadType.SERVICE_AND_PRODUCT_REVIEW: ["productUrl", "imageUrl", "name", "sku", "productReviewInvitationTemplateId"],
    PayloadType.SERVICE_AND_PRODUCT_REVIEW_SKU: ["productSkus", "productReviewInvitationTemplateId"],
}

# All product-related fields (reset to "off" when the invitation type changes)
ALL_PRODUCT_FIELDS = PRODUCT_FIELDS + ["productSkus", "productReviewInvitationTemplateId"]

TRUSTPILOT_SCRIPT_TAG = '<script type="application/json+trustpilot">'

RANDOM_PRODUCT_NAMES = [
    "Wireless Bluetooth Headphones", "Organic Cotton T-Shirt", "Stainless Steel Water Bottle",
    "LED Desk Lamp", "Bamboo Cutting Board", "Yoga Mat Pro", "Ceramic Coffee Mug",
    "Leather Wallet", "Running Shoes", "Portable Phone Charger", "Cast Iron Skillet",
    "Noise Cancelling Earbuds", "Canvas Backpack", "Smart Watch Band", "Glass Food Container",
    "Memory Foam Pillow", "Electric Toothbrush", "Silicone Baking Mat", "Titanium Sunglasses",
    "Wool Beanie Hat", "Insulated Lunch Bag", "Digital Kitchen Scale", "Hiking Boots",
    "Plant-Based Protein Bar", "Reusable Shopping Bag", "Aromatherapy Diffuser",
    "Mechanical Keyboard", "Cotton Bed Sheets", "Travel Neck Pillow", "Stainless Steel Tumbler",
]

RANDOM_BRANDS = [
    "Acme", "NovaTech", "EcoLine", "PrimeCraft", "ZenWare", "UrbanEdge",
    "SkyBound", "PureForm", "VoltAge", "TerraGoods", "AquaFlow", "SilkPath",
]

class PayloadBuilder:
    """Builds the payload using a clean dictionary approach."""

    def __init__(self, payload_type: PayloadType, templates: dict, product_templates: dict, settings: dict, config: dict = None):
        self.payload_type = payload_type
        self.templates = templates
        self.product_templates = product_templates
        self.settings = settings
        self.config = config or {}

    def build(self) -> dict:
        """Constructs the final payload dictionary directly based on type."""
        payload = self._build_base_payload()

        if self.payload_type == PayloadType.SERVICE_AND_PRODUCT_REVIEW:
            payload.update(self._build_product_payload())
        elif self.payload_type == PayloadType.SERVICE_AND_PRODUCT_REVIEW_SKU:
            payload.update(self._build_product_sku_payload())

        return payload

    def _build_base_payload(self) -> dict:
        base_payload = {}
        for key, config in self.settings.items():
            if config.get("basePayload") and config.get("checkbox_value") == "on":
                value = config.get("value")
                
                # Format specific fields
                if key == "tags":
                    value = split_csv(value)
                elif key in ["preferredSendTime", "productReviewInvitationPreferredSendTime"]:
                    value = self._get_preferred_send_time(value)
                elif key == "templateId":
                    value = self.templates.get(value, value)
                elif key == "productReviewInvitationTemplateId":
                    value = self.product_templates.get(value, value)
                    
                if value is not None and value != "":
                    base_payload[key] = value
                    
        return base_payload

    def _build_product_payload(self) -> dict:
        # Check if random product generation is enabled
        if self.config.get("randomProducts") == "on":
            return self._build_random_products()

        product = {}
        for key in PRODUCT_FIELDS:
            field = self.settings.get(key, {})
            if field.get("checkbox_value") == "on" and field.get("value"):
                product[key] = field["value"]

        return {"products": [product]} if product else {}

    def _build_random_products(self) -> dict:
        """Generate N random products for the payload."""
        try:
            count = int(self.config.get("randomProductsCount", "3"))
        except (ValueError, TypeError):
            count = 3
        count = max(1, min(count, 50))  # Clamp between 1-50

        products = []
        used_names = set()

        for _ in range(count):
            # Pick a unique-ish product name
            name = random.choice(RANDOM_PRODUCT_NAMES)
            while name in used_names and len(used_names) < len(RANDOM_PRODUCT_NAMES):
                name = random.choice(RANDOM_PRODUCT_NAMES)
            used_names.add(name)

            sku = random_string(string.ascii_uppercase, 3) + "-" + random_string(string.digits, 4)
            product_id = random_string(string.digits, 5)

            products.append({
                "productUrl": f"http://www.mycompanystore.com/products/{product_id}.html",
                "imageUrl": f"http://www.mycompanystore.com/products/images/{product_id}.jpg",
                "name": name,
                "sku": sku,
                "brand": random.choice(RANDOM_BRANDS),
            })

        return {"products": products}

    def _build_product_sku_payload(self) -> dict:
        field = self.settings.get("productSkus", {})
        if field.get("checkbox_value") == "on":
            skus = split_csv(field.get("value", ""))
            if skus:
                return {"productSkus": skus}
        return {}

    def _get_preferred_send_time(self, days: str) -> str:
        """Calculates the preferred send time."""
        if not days or not days.isdigit():
            days = '0'
        days = days[:7]  # Guard against overflowing timedelta

        preferred_date = datetime.now() + timedelta(days=int(days))
        return preferred_date.isoformat(timespec="seconds")


def split_csv(value: str) -> list[str]:
    """Split a comma-separated string into a list of non-empty, stripped items."""
    return [v.strip() for v in value.split(",") if v.strip()]


def random_string(alphabet: str, length: int) -> str:
    return ''.join(random.choices(alphabet, k=length))

def generate_html_payload(payload: dict) -> str:
    sds = json.dumps(payload, indent=4)
    return f"""<html>
<head>
</head>
<body>
<p>Hi!<br>
How are you?<br>
</p>
<!--
{TRUSTPILOT_SCRIPT_TAG}
{sds}
</script>
-->
</body>
</html>"""

def parse_invitation_type(type_string: str) -> PayloadType:
    mapping = {
        "service review": PayloadType.SERVICE_REVIEW,
        "service & product review(add/update product review)": PayloadType.SERVICE_AND_PRODUCT_REVIEW,
        "service & product review using sku": PayloadType.SERVICE_AND_PRODUCT_REVIEW_SKU
    }
    return mapping.get((type_string or "").lower(), PayloadType.SERVICE_REVIEW)


def extract_json_from_html(html_content: str) -> str:
    """Extract the JSON payload from the Trustpilot script block in the HTML."""
    if not html_content or TRUSTPILOT_SCRIPT_TAG not in html_content:
        return ""
    return html_content.split(TRUSTPILOT_SCRIPT_TAG, 1)[1].split("</script>", 1)[0].strip()
