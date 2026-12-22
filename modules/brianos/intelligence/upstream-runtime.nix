{ pkgs }:
let
  platform = if pkgs.stdenv.hostPlatform.isAarch64 then "arm64" else "amd64";
  sourceArchive = pkgs.fetchurl {
    url = "https://codeload.github.com/miuuyy/codex-chatgpt-web/tar.gz/7e18e5217b468393b84dbd648fb26def90f468f1";
    sha256 = "e6b659810292c78f4b542cbae02814138042739686352049160c374e1c257364";
  };
  hashes = {
    amd64 = "7f0d32039f117f5506097078cc78db85d041113c811090a1ec8cc0159755ce88";
    arm64 = "216f30767c705902e2107364d34aa601c3e8a16e8cce98a1a1e6bceaa4888db2";
  };
in pkgs.stdenv.mkDerivation {
  pname = "brianos-web-harness-runtime";
  version = "6.2.1";
  src = pkgs.fetchurl {
    url = "https://github.com/miuuyy/codex-chatgpt-web/releases/download/v6.2.1/codex-chatgpt-web-linux-${platform}.tar.gz";
    sha256 = hashes.${platform};
  };
  sourceRoot = ".";
  nativeBuildInputs = [ pkgs.autoPatchelfHook pkgs.makeWrapper pkgs.python3 ];
  buildInputs = [ pkgs.stdenv.cc.cc.lib pkgs.openssl pkgs.zlib ];
  dontBuild = true;
  installPhase = ''
    mkdir -p $out/libexec/brianos-web $out/bin
    cp -r app runtime LICENSE LICENSES THIRD_PARTY_NOTICES.txt manifest.json $out/libexec/brianos-web/
    chmod u+w $out/libexec/brianos-web/app/cli.js
    python3 ${./patch-web-runtime.py} $out/libexec/brianos-web/app/cli.js
    mkdir -p $out/libexec/brianos-web/upstream $out/libexec/brianos-web/integration
    tar -xzf ${sourceArchive} --strip-components=1 -C $out/libexec/brianos-web/upstream
    ln -s ../app/node_modules $out/libexec/brianos-web/upstream/node_modules
    cp ${./tunnel-control.ts} $out/libexec/brianos-web/integration/tunnel-control.ts
    makeWrapper $out/libexec/brianos-web/runtime/bun $out/bin/brianos-web-tunnel \
      --add-flags "$out/libexec/brianos-web/integration/tunnel-control.ts" \
      --set BRIANOS_WEB_SOURCE "$out/libexec/brianos-web/upstream"
    cp ${./manual-verification.mjs} $out/libexec/brianos-web/integration/manual-verification.mjs
    cp ${./catalog-account.mjs} $out/libexec/brianos-web/integration/catalog-account.mjs
    cp ${./catalog-probe.ts} $out/libexec/brianos-web/integration/catalog-probe.ts
    makeWrapper $out/libexec/brianos-web/runtime/bun $out/bin/brianos-web-catalog \
      --add-flags "$out/libexec/brianos-web/integration/catalog-probe.ts" \
      --set BRIANOS_WEB_SOURCE "$out/libexec/brianos-web/upstream"
    makeWrapper $out/libexec/brianos-web/runtime/bun $out/bin/brianos-web-runtime \
      --add-flags "$out/libexec/brianos-web/app/cli.js" \
      --set BRIANOS_WEB_VERIFICATION_HELPER "$out/libexec/brianos-web/integration/manual-verification.mjs" \
      --prefix PATH : ${pkgs.lib.makeBinPath [ pkgs.chromium pkgs.codex pkgs.dotool pkgs.pulseaudio pkgs.grim pkgs.ffmpeg ]}
  '';
  meta = { license = pkgs.lib.licenses.mit; platforms = [ "x86_64-linux" "aarch64-linux" ]; };
}
