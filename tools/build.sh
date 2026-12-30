#!/bin/bash
# Rebuilds the assets one at a time to keep memory use low.
#   tools/build.sh                                   everything
#   tools/build.sh underbone_motorcycle farmer       only the ones listed
#   FAST=1 tools/build.sh luxury_mpv                 small photos, no LODs
#   CPU=1 tools/build.sh monas                       render the photos on the CPU, for when GPU memory is short
# Buildings and nature use the photos in tools/textures.
# Characters and heads need the raw Rocketbox and BVH files: SOURCES=/path/to/sources (see CREDITS.md).
cd "$(dirname "$0")/.." || exit 1
BLENDER=${BLENDER:-blender}; ASSETS=${ASSETS:-$PWD/assets}; LOGS=$(mktemp -d)
TRADITIONAL="melayu_man batak_toba_man batak_toba_woman simalungun_man simalungun_woman minang_man minang_woman javanese_man javanese_woman balinese_man balinese_woman villager_man villager_woman"
WORK="civil_servant_man civil_servant_woman soldier police_officer tax_officer doctor pilot"
OBJECTS="maxi_scooter_sport maxi_scooter_elegant underbone_motorcycle luxury_mpv electric_suv intercity_bus city_bus angkot pickup_truck becak motor_yacht downhill_bike delman bakso_cart bakso_cart_printed bakso_cart_aluminium ojol_helmet delivery_bag"; LANDMARKS="borobudur borobudur_stupa borobudur_stupa_open lawang_sewu monas gedung_sate ampera_bridge gbk_stadium kl_tower"; STREET="traffic_light pedestrian_bridge utility_pole pecel_lele_banner"; CHARACTERS="ojol_rider farmer shopkeeper $TRADITIONAL $WORK"
JACKETS="ojol_jacket_bomber ojol_jacket_panel ojol_jacket_chevron ojol_jacket_windbreaker ojol_jacket_night"
WORN="leather_shoes_black leather_shoes_brown combat_boots peaked_cap beret songkok belt_black belt_brown belt_service belt_field staff_card_blue staff_card_yellow"
PARTS=$(basename -s .py tools/parts/*.py | tr '\n' ' ')
BUILDINGS="kampung_house joglo shophouse warung market_stall small_mosque guard_post closed_kiosk paddy_hut bakso_stall_carved pecel_lele_tent split_gate apartment_block tower_glass tower_ribbon tower_fins minimarket fuel_station coffee_kiosk bubble_tea_stand cluster_gate cluster_house coffee_shop_corner coffee_shop_glass colonial_house colonial_corner_building colonial_long_block old_trading_house kerala_gatehouse ottoman_house pool_deck pool_night pool_garden pool_patio"
NATURE="coconut_palm banana_plant bamboo_clump rain_tree mango_tree rice_plants grass_clump boulders rice_terrace volcano rice_seedlings rice_growing rice_sheaf paddy_field pond puddle irrigation_canal water_surface"
PRODUCTS="instant_noodle_pack instant_noodle_cup tea_bottle energy_drink coffee_sachets chili_sauce fish_sauce condensed_milk water_gallon gas_cylinder store_shelf smartphone feature_phone iced_tea_glass pocket_gimbal_camera camera_battery_handle camera_mini_tripod camera_wrist_strap camera_cover camera_clip_microphone usb_c_cable camera_strap_mount camera_pouch"
MARKET="goods_sack wooden_crate market_umbrella"
INSTRUMENTS="saron bonang kenong gong gambang gender kendang gamelan_set"
FURNITURE="wooden_table wooden_chair plastic_chair plastic_stool office_desk meeting_table office_chair filing_cabinet standing_mirror"
OFFICE="glass_partition glass_door desktop_computer water_dispenser potted_plant floor_ceramic floor_parquet floor_cement_tile floor_terrazzo floor_carpet office_room abandoned_corridor"
HEADS="head_man_01 head_man_02 head_man_03 head_man_04 head_man_05 head_woman_01 head_woman_02 head_woman_03 head_woman_04"
HAIR="hair_curtain hair_textured_fringe hair_side_swept hair_brush_up hair_curly_fringe hair_bowl hair_long_straight hair_long_bangs hair_bob hair_ponytail hair_wavy_long"
failed=0
for n in ${@:-$OBJECTS $PARTS $CHARACTERS $JACKETS $WORN $HEADS $HAIR $BUILDINGS $NATURE $PRODUCTS $MARKET $INSTRUMENTS $FURNITURE $OFFICE $LANDMARKS $STREET}; do
  if [[ " $CHARACTERS " == *" $n "* ]]; then
    [ -d "$SOURCES/rb" ] || { echo "SKIP  $n: SOURCES is not set"; continue; }
    "$BLENDER" -b --factory-startup -P tools/characters/character.py -- "$n" "$SOURCES" "$ASSETS" > "$LOGS/$n.log" 2>&1
  elif [[ " $HEADS " == *" $n "* ]]; then
    [ -d "$SOURCES/rb" ] || { echo "SKIP  $n: SOURCES is not set"; continue; }
    "$BLENDER" -b --factory-startup -P tools/heads/head.py -- "$n" "$SOURCES" "$ASSETS" > "$LOGS/$n.log" 2>&1
    [ "$n" = head_man_05 ] && "$BLENDER" -b --factory-startup -P tools/heads/head_parts.py -- "$n" "$ASSETS" > "$LOGS/$n.log" 2>&1
  elif [[ " $HAIR " == *" $n "* ]]; then
    "$BLENDER" -b --factory-startup -P tools/heads/hair.py -- "$n" "$ASSETS" > "$LOGS/$n.log" 2>&1
  elif [[ " $JACKETS " == *" $n "* ]]; then
    "$BLENDER" -b --factory-startup -P tools/clothing/ojol_jacket.py -- "$n" "$ASSETS" > "$LOGS/$n.log" 2>&1
  else
    f=$(ls tools/*/"$n".py 2>/dev/null | head -1); [ -n "$f" ] || { echo "NOT FOUND $n"; failed=1; continue; }
    "$BLENDER" -b --factory-startup -P "$f" -- "$ASSETS" > "$LOGS/$n.log" 2>&1
  fi
  if grep -qE "^(ASSETS|DONE)" "$LOGS/$n.log"; then echo "BUILT $n"; else echo "FAILED $n: $LOGS/$n.log"; failed=1; fi
done
python3 tools/catalog.py; exit $failed
