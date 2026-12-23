shot() {
  screencapture -x "$1.png"; sips -Z 1600 "$1.png" >/dev/null
  echo "BEGIN $1"; base64 -i "$1.png" | fold -w 4000; echo "END $1"
}
mkdir -p ~/Library/Fonts ~/.config/ghostty; cp fonts/*.ttf ~/Library/Fonts/
cat > /tmp/show.sh <<EOF
cat $PWD/fake-keys.txt; printf 'split: \033[32mpassword=\033[31mhunter2\033[0m\n'; sleep 200
EOF
for app in iterm2; do brew install --cask $app 2>&1 | tail -3; done
ls /Applications | tr '\n' ' '
mkdir -p ~/Library/Application\ Support/iTerm2/DynamicProfiles
cat > ~/Library/Application\ Support/iTerm2/DynamicProfiles/h.json <<EOF
{"Profiles":[{"Name":"Hush","Guid":"hush-1","Normal Font":"HushMono-Regular 14","ASCII Ligatures":true,"Custom Command":"Yes","Command":"/bin/bash /tmp/show.sh"}]}
EOF
defaults write com.googlecode.iterm2 "Default Bookmark Guid" -string hush-1
defaults write com.googlecode.iterm2 SUEnableAutomaticChecks -bool false
iterm() {
  /Applications/iTerm.app/Contents/MacOS/iTerm2 >/tmp/i.log 2>&1 & sleep 12; echo; shot $1; kill $!; sleep 2
}
defaults write com.googlecode.iterm2 ZippyTextDrawing -bool false; iterm iterm-plain
defaults write com.googlecode.iterm2 UseMetal -bool false; iterm iterm-cpu
strings /Applications/iTerm.app/Contents/MacOS/iTerm2 | grep -i zippy | head -5
