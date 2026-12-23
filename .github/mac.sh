shot() {
  screencapture -x "$1.png"; sips -Z 1600 "$1.png" >/dev/null
  echo "BEGIN $1"; base64 -i "$1.png" | fold -w 4000; echo "END $1"
}
mkdir -p ~/Library/Fonts; cp fonts/*.ttf ~/Library/Fonts/
cat > /tmp/show.sh <<EOF
clear; cat $PWD/fake-keys.txt; printf 'split: \033[32mpassword=\033[31mhunter2\033[0m\n'; sleep 100
EOF
chmod +x /tmp/show.sh
brew install --cask iterm2 ghostty wezterm 2>&1 | tail -2
defaults write com.googlecode.iterm2 PromptOnQuit -bool false
mkdir -p ~/Library/Application\ Support/iTerm2/DynamicProfiles ~/.config/ghostty
cat > ~/Library/Application\ Support/iTerm2/DynamicProfiles/h.json <<EOF
{"Profiles":[{"Name":"Hush","Guid":"hush-1","Normal Font":"HushMono-Regular 14","ASCII Ligatures":true,"Custom Command":"Yes","Command":"/bin/bash /tmp/show.sh"}]}
EOF
defaults write com.googlecode.iterm2 "Default Bookmark Guid" -string hush-1
open -a iTerm; sleep 10; shot iterm; pkill -x iTerm2; sleep 1
printf 'font-family = Hush Mono\ncommand = /bin/bash /tmp/show.sh\n' > ~/.config/ghostty/config
open -a Ghostty; sleep 8; shot ghostty; pkill -x ghostty; sleep 1
osascript -e 'tell application "Terminal" to do script "bash /tmp/show.sh"' -e 'tell application "Terminal" to set font name of current settings of window 1 to "HushMono-Regular"' -e 'tell application "Terminal" to activate'; sleep 5; shot terminal-app
