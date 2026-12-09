#!/bin/bash
# KB の概念図（drawio.svg）を 2倍の PNG にする（白背景）。名前からセット番号を外す。
set -e
KB=/home/box/study/aws-saa-kb/diagrams; OUT=/workspace/hyperframes-aws/video03/project/assets/diagrams; TMP=$(mktemp -d)
conv(){ src=$1; dst=$2; w=$3; h=$4
  cp "$KB/$src" "$TMP/in.svg"
  echo "<html><body style='margin:0;background:#fff'><img src='in.svg' style='width:${w}px;height:${h}px;display:block'></body></html>" > "$TMP/i.html"
  google-chrome --headless=new --no-sandbox --disable-gpu --hide-scrollbars --force-device-scale-factor=2 --window-size=$w,$h --screenshot="$OUT/$dst" "file://$TMP/i.html" >/dev/null 2>&1
  echo "$dst"; }
conv set29-pre-s3-oac.drawio.svg c03-s3-oac.png 1094 693
conv oac-two-sided-setup.drawio.svg c09-oac-two-sided.png 1194 783
conv set29-pre-geo-restriction.drawio.svg c07-geo-restriction.png 1103 668
conv set29-pre-price-class.drawio.svg c08-price-class.png 1094 683
conv set29-explain-oai-sse-kms-ng.drawio.svg c14-oai-sse-kms-ng.png 1094 743
conv set29-explain-oac-sse-kms-ok.drawio.svg c15-oac-sse-kms-ok.png 1094 743
conv sse-kms-audit-and-key-control.drawio.svg c21-sse-kms-audit.png 1473 913
rm -rf "$TMP"
