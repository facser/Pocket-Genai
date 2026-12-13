#!/bin/sh
# 重新產生六個角色的綁定 PSD（在 live2d 資料夾執行：sh build_all.sh）。PSD 原檔在 ../PSD版。
# 裁切值是 ComfyUI 實際用的值（2026-12-11 由原圖比對確認，部分和 crops.json 的建議值不同）。
PY=${PY:-python}
D=../PSD版
$PY build_rig_psd.py --a $D/阿嘉莎.psd --a-crop 900,0,1920,1603 --b $D/阿嘉莎_wide.psd --b-crop 600,0,2720,1603 --hide ears-r --out 阿嘉莎_rig.psd
$PY build_rig_psd.py --a $D/嘉蕾兒修女_wide.psd --a-crop 384,0,1728,1072 --out 嘉蕾兒修女_rig.psd
$PY build_rig_psd.py --a $D/幸運女神擬人.psd --a-crop 900,0,1920,1603 --b $D/幸運女神擬人_wide.psd --b-crop 832,0,2640,1603 --out 幸運女神_rig.psd
$PY build_rig_psd.py --a $D/哈莉亞.psd --a-crop 900,0,1920,1603 --b $D/哈莉亞_wide.psd --b-crop 672,0,2704,1603 --out 哈莉亞_rig.psd
$PY build_rig_psd.py --a "$D/毒牙（綠龍擬人）_wide.psd" --a-crop 896,0,2640,1603 --out 毒牙_rig.psd
$PY build_rig_psd.py --a $D/法術熔爐擬人.psd --a-crop 1150,0,1920,1603 --b $D/法術熔爐擬人_wide.psd --b-crop 912,0,2400,1603 --out 法術熔爐_rig.psd
