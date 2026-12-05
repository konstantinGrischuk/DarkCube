#!/bin/bash
set -ex

VERSION=0.10.18+cargo-0.92.0
FOLDER=$(mktemp -d)

#RHEL build fails with flags
unset RUSTFLAGS

OUTPUT_FOLDER=~/.cargo/bin

mkdir -p ${OUTPUT_FOLDER}

mv cargo-c-${VERSION} ${FOLDER}

pushd $FOLDER
pushd cargo-c-${VERSION}

rm -f Cargo.lock

mkdir -p .cargo
cat << EOF > .cargo/config
[source.local-registry]
directory = "vendor"

[source.crates-io]
registry = "https://crates.io"
replace-with = "local-registry"

EOF

cargo build --offline

cp ${FOLDER}/cargo-c-${VERSION}/target/debug/cargo-cbuild ${OUTPUT_FOLDER}
cp ${FOLDER}/cargo-c-${VERSION}/target/debug/cargo-cinstall ${OUTPUT_FOLDER}
