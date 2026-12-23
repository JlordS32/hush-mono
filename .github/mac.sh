shot() {
  screencapture -x "$1.png"; sips -Z 1600 "$1.png" >/dev/null
  echo "BEGIN $1"; base64 -i "$1.png" | fold -w 4000; echo "END $1"
}
mkdir -p ~/Library/Fonts ~/.config/ghostty; cp fonts/*.ttf ~/Library/Fonts/
cat > /tmp/show.sh <<EOF
clear; cat $PWD/fake-keys.txt; printf 'split: \033[32mpassword=\033[31mhunter2\033[0m\n'; sleep 200
EOF
for app in iterm2 ghostty wezterm; do brew install --cask $app 2>&1 | tail -3; done
ls /Applications | tr '\n' ' '
mkdir -p ~/Library/Application\ Support/iTerm2/DynamicProfiles
cat > ~/Library/Application\ Support/iTerm2/DynamicProfiles/h.json <<EOF
{"Profiles":[{"Name":"Hush","Guid":"hush-1","Normal Font":"HushMono-Regular 14","ASCII Ligatures":true,"Custom Command":"Yes","Command":"/bin/bash /tmp/show.sh"}]}
EOF
defaults write com.googlecode.iterm2 "Default Bookmark Guid" -string hush-1
defaults write com.googlecode.iterm2 SUEnableAutomaticChecks -bool false
/Applications/iTerm.app/Contents/MacOS/iTerm2 >/tmp/i.log 2>&1 & sleep 15; shot iterm; kill %1; tail -3 /tmp/i.log
printf 'font-family = Hush Mono\ncommand = /bin/bash /tmp/show.sh\nauto-update = off\n' > ~/.config/ghostty/config
/Applications/Ghostty.app/Contents/MacOS/ghostty >/tmp/g.log 2>&1 & sleep 12; shot ghostty; kill %2; tail -3 /tmp/g.log
printf 'return {font=require("wezterm").font("Hush Mono")}' > /tmp/wz.lua
/Applications/WezTerm.app/Contents/MacOS/wezterm-gui --config-file /tmp/wz.lua start --always-new-process -- /bin/bash /tmp/show.sh >/tmp/w.log 2>&1 & sleep 10; shot wezterm; kill %3; tail -3 /tmp/w.log
cat > /tmp/p.swift <<'EOF'
import AppKit
let font = NSFont(name: "HushMono-Regular", size: 14)!
let data = try! NSKeyedArchiver.archivedData(withRootObject: font, requiringSecureCoding: false)
let profile: NSDictionary = ["name": "Hush", "type": "Window Settings", "Font": data, "FontAntialias": true, "CommandString": "/bin/bash /tmp/show.sh", "RunCommandAsShell": true]
profile.write(toFile: "/tmp/Hush.terminal", atomically: true)
EOF
swift /tmp/p.swift && open /tmp/Hush.terminal; sleep 12; shot terminal-app
