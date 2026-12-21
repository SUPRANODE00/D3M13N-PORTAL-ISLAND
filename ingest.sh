#!/usr/bin/env bash
set -euo pipefail

mkdir -p data

if [[ -f "data/core_sample_log.las" ]]; then
  sed -e '/^[#~]/d' -e 's/[[:space:]]\+/,/g' -e 's/\bNA\b/NULL/gi' data/core_sample_log.las | \
    awk -F',' '$1 ~ /^[0-9.]+$/ && $2 != "-999.25" && $2 != "NULL" {print $1 "," $2 "," $3}' > data/normalized_potentials.csv
else
  cat << 'CSV' > data/normalized_potentials.csv
102.35,-14.2,48.5
102.45,-32.8,76.1
145.75,-11.0,42.0
145.85,-29.4,81.3
189.15,-9.5,39.8
189.25,-28.1,88.4
CSV
fi

printf '%s\n' "8328977077" | \
  sed -E 's/[^0-9]//g; s/^([0-9]{10})$/1\1/' | \
  awk '{
    e164 = "+" $0;
    rev = "";
    for (i = length($0); i >= 1; i--) rev = rev (i < length($0) ? "." : "") substr($0, i, 1);
    print $0 "," e164 "," rev ".e164.arpa"
  }' > data/normalized_msisdn.csv
