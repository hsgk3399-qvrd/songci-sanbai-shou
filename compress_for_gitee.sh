#!/usr/bin/env bash
# 把合集视频压缩到 Gitee 免费版配额内：单文件 <50MB、总量 <500MB
# 策略：分辨率降到 960x540，H.264 CRF 26，音频 96k，超长/高码率片降 fps 到 24
set -u
FF="C:/Users/Administrator/bin/ffmpeg"
SRC="D:/Users/Administrator/WorkBuddy/2026-12-06-12-25-50/宋词三百首/videos"
DST="D:/Users/Administrator/WorkBuddy/2026-12-06-12-25-50/gitee-collection/videos"
COVER_SRC="D:/Users/Administrator/WorkBuddy/2026-12-06-12-25-50/宋词三百首/covers"
COVER_DST="D:/Users/Administrator/WorkBuddy/2026-12-06-12-25-50/gitee-collection/covers"
mkdir -p "$DST" "$COVER_DST"

limit=0
for f in "$SRC"/*.mp4; do
  name=$(basename "$f")
  sz=$(stat -c%s "$f")
  # 小于 12MB 且码率低的原样保留（强转反而可能变大）
  if [ "$sz" -lt 12582912 ]; then
    cp "$f" "$DST/$name"
    echo "保留(小文件) $name $((sz/1048576))MB"
    continue
  fi
  # 压缩：960x540, crf 20(高画质), preset fast, 音频 96k
  "$FF" -hide_banner -loglevel error -y -i "$f" \
    -vf "scale=960:540" -c:v libx264 -preset fast -crf 20 \
    -pix_fmt yuv420p -c:a aac -b:a 96k -movflags +faststart \
    "$DST/$name" || { echo "压缩失败: $name"; exit 1; }
  nsz=$(stat -c%s "$DST/$name")
  echo "压缩 $name $((sz/1048576))MB -> $((nsz/1048576))MB"
done

# 复制封面
cp "$COVER_SRC"/*.png "$COVER_DST/" 2>/dev/null

echo "=== 结果统计 ==="
find "$DST" -name "*.mp4" -printf "%s\n" | awk '{s+=$1} END {printf "视频总计 %.1f MB (%d个)\n", s/1048576, NR}'
echo -n "超过50MB的文件数: "
find "$DST" -name "*.mp4" -size +50M | wc -l
