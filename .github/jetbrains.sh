shot() { import -window root "$1.png"; echo "BEGIN $1"; base64 -w 4000 "$1.png"; echo "END $1"; }
sudo apt-get update -qq; sudo apt-get install -y -qq xvfb imagemagick openbox >/dev/null
mkdir -p ~/.fonts ide; cp fonts/*.ttf ~/.fonts; fc-cache -f
curl -sSL https://download.jetbrains.com/idea/ideaIC-2025.2.5.tar.gz | tar xz -C ide --strip-components 1
conf=~/.config/JetBrains/IdeaIC2025.2; mkdir -p $conf/options
cat > $conf/idea64.vmoptions <<'EOF'
-Djb.consents.confirmation.enabled=false
-Djb.privacy.policy.text=<!--999.999-->
-Didea.trust.all.projects=true
-Dide.no.platform.update=true
EOF
export DISPLAY=:9
Xvfb :9 -screen 0 1100x700x24 >/dev/null 2>&1 &
sleep 2; openbox >/dev/null 2>&1 &
mkdir demo; cp fake-keys.txt demo/keys.txt
printf 'password: hunter2\nDB_PASSWORD: "abc"\ntoken: abc123\n' > demo/b.yaml; printf 'db.password=hunter2\nAPI_KEY=abc123\n' > demo/c.properties
for lig in true false; do
  echo "<application><component name=\"DefaultFont\"><option name=\"VERSION\" value=\"1\"/><option name=\"FONT_SIZE\" value=\"15\"/><option name=\"FONT_FAMILY\" value=\"Hush Mono\"/><option name=\"USE_LIGATURES\" value=\"$lig\"/></component></application>" > $conf/options/editor-font.xml
  timeout 100 ide/bin/idea $PWD/demo >/tmp/i$lig.log 2>&1 &
  sleep 40
  for f in keys.txt b.yaml c.properties; do timeout 20 ide/bin/idea $PWD/demo/$f >/dev/null 2>&1 & sleep 6; shot jb-$lig-$f; done
  pkill -f ide/jbr; sleep 3
done
tail -3 /tmp/itrue.log
