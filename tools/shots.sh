#!/bin/bash
# usage: tools/shots.sh <outDir> [nameFilter | id,id,...] [mut] [form] [moveId] [clip%]   (needs ./gradlew classes printCp first; classpath cached in build/cp.txt)
# env: SHOT="-Dshot.size=480 -Dshot.cubes=true -Dshot.lod=1.7"; runs one process per CPU core
cd "$(dirname "$0")/.." || exit 1
[ -f build/cp.txt ] || ./gradlew -q printCp | grep '^CP=' | sed 's/^CP=//' > build/cp.txt
CP="$(cat build/cp.txt):build/classes/java/main"
mkdir -p build/tools && javac -nowarn -XDignore.symbol.file -cp "$CP" -d build/tools tools/ModelShot.java || exit 1
N=$(nproc); rc=0; pids=()
for i in $(seq 0 $((N - 1))); do java -Djava.awt.headless=true $SHOT -Dshot.part=$i -Dshot.parts=$N -cp "$CP:build/tools" ModelShot "$@" & pids+=($!); done
for p in "${pids[@]}"; do wait $p || rc=1; done
exit $rc
