#!/usr/bin/env bash
set -u

# ---- Config ----
APP_DIR="${APP_DIR:-/app}"
MEDIA_DIR="${MEDIA_DIR:-$APP_DIR/media/icons/amenities}"
TABLER_BASE="${TABLER_BASE:-https://cdn.jsdelivr.net/npm/@tabler/icons@latest/icons/outline}"

mkdir -p "$MEDIA_DIR"

green() { printf "\033[32m%s\033[0m\n" "$*"; }
yellow() { printf "\033[33m%s\033[0m\n" "$*"; }
red() { printf "\033[31m%s\033[0m\n" "$*"; }

echo "==> Seeding amenities with Tabler icons…"
echo "    APP_DIR=$APP_DIR"
echo "    MEDIA_DIR=$MEDIA_DIR"
echo "    TABLER_BASE=$TABLER_BASE"

# Each line: slug|Display Name|iconName1,iconName2(optional fallbacks)
read -r -d '' ITEMS <<'EOF'
wifi|Wi-Fi|wifi
fridge|Fridge|fridge
washing-machine|Washing machine|wash-machine
air-conditioner|Air conditioner|air-conditioning,snowflake
parking|Parking|parking,car-garage
elevator|Elevator|elevator
video-security|Video security|device-cctv,shield-lock
pool|Pool|pool
gym|Gym|barbell
mini-market|Mini market|building-store
super-market|Super market|shopping-cart
korzinka-nearby|Korzinka nearby|shopping-bag
park|Park|trees
cafe|Cafe|coffee
cinema|Cinema|movie
heater|Heater|flame
gas|Gas|gas-station
tv|TV|device-tv
microwave|Microwave|microwave
router|Router|router
bed|Bed|bed
sofa|Sofa|armchair
bathroom|Bathroom|bath,toilet-paper
desk|Desk|desk
wardrobe|Wardrobe|clothes-rack,hanger
vacuum|Vacuum cleaner|vacuum-cleaner
pets-allowed|Pets allowed|paw
no-smoking|No smoking|smoking-no
bicycle-parking|Bicycle parking|bike
smart-home|Smart home|smart-home
security-door|Security door|door,shield-lock
key-locked|Keyed access|key,lock
fan|Fan|car-fan,car-fan-1
temperature-control|Temperature control|temperature,thermometer
EOF

SEED_DATA="["

# Download helper: tries candidates until one works
download_icon() {
  local dest="$1"; shift
  local tried=0
  for name in "$@"; do
    tried=1
    url="${TABLER_BASE}/${name}.svg"
    if curl -fsSL "$url" -o "$dest"; then
      echo "$name"
      return 0
    fi
  done
  return 1
}

# Iterate
while IFS='|' read -r SLUG LABEL CANDIDATES; do
  [ -z "$SLUG" ] && continue
  IFS=',' read -r -a cand <<<"$CANDIDATES"
  OUT_PATH="$MEDIA_DIR/${SLUG}.svg"

  ICON_USED=""
  if ICON_USED=$(download_icon "$OUT_PATH" "${cand[@]}"); then
    printf "  %b %-16s %b <- %s.svg\n" "$(green ✓)" "$SLUG" "" "$ICON_USED"
  else
    printf "  %b %-16s icon download failed — keeping existing if any\n" "$(yellow '⚠')" "$SLUG"
  fi

  # Build JSON row for Python
  # (Use the file if it exists; otherwise pass empty to avoid overwriting existing icons)
  if [ -f "$OUT_PATH" ]; then
    ICON_PATH="$OUT_PATH"
  else
    ICON_PATH=""
  fi
  # escape quotes in LABEL (shouldn't be any but be safe)
  SAFE_LABEL=${LABEL//\"/\\\"}
  SAFE_SLUG=${SLUG//\"/\\\"}
  SAFE_ICON=${ICON_PATH//\"/\\\"}
  SEED_DATA+='{"slug":"'"$SAFE_SLUG"'","name":"'"$SAFE_LABEL"'","icon_path":"'"$SAFE_ICON"'"} ,'
done <<<"$ITEMS"

SEED_DATA="${SEED_DATA%,}]"

# Feed into Django
cd "$APP_DIR"
python manage.py shell <<PY
import json, os
from django.core.files import File
from django.utils.text import slugify
from flats.models import Amenity

data = json.loads('''$SEED_DATA''')

created, updated, skipped = 0,0,0
for row in data:
    slug = row["slug"] or slugify(row["name"])
    name = row["name"]
    icon_path = row["icon_path"]
    obj, is_created = Amenity.objects.update_or_create(
        slug=slug,
        defaults={"name": name},
    )
    if icon_path and os.path.exists(icon_path):
        with open(icon_path, "rb") as fh:
            # Store with a stable filename: <slug>.svg
            obj.icon.save(f"{slug}.svg", File(fh), save=True)
    if is_created:
        created += 1
    else:
        updated += 1
print(f"SEED DONE -> created={created}, updated={updated}, total={len(data)}")
PY

echo "==> Done."
