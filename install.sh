#!/bin/bash

# Install oh-my-zsh
sh -c "$(curl -fsSL https://raw.githubusercontent.com/ohmyzsh/ohmyzsh/master/tools/install.sh)"

# Link stuff
ln -s ~/dotfiles/.zshrc ~
ln -s ~/dotfiles/.vimrc ~
ln -s ~/dotfiles/.gitconfig ~
ln -s ~/dotfiles/mariusz.zsh-theme ~/.oh-my-zsh/themes/

# Share one set of agent instructions between Claude, Codex, and Pi
mkdir -p ~/.claude/rules ~/.claude/commands \
         ~/.codex/hooks ~/.codex/rules ~/.codex/prompts \
         ~/.pi/agent/extensions

ln -sfn ~/dotfiles/AGENTS.md ~/.claude/CLAUDE.md
ln -sfn ~/dotfiles/claude/settings.json ~/.claude/settings.json
ln -sfn ~/dotfiles/claude/rules/pstack-models.md ~/.claude/rules/pstack-models.md
ln -sfn ~/dotfiles/claude/commands/rams.md ~/.claude/commands/rams.md

ln -sfn ~/dotfiles/AGENTS.md ~/.codex/AGENTS.md
ln -sfn ~/dotfiles/codex/hooks.json ~/.codex/hooks.json
ln -sfn ~/dotfiles/codex/hooks/test-hook.py ~/.codex/hooks/test-hook.py
ln -sfn ~/dotfiles/codex/hooks/test-hook.sb ~/.codex/hooks/test-hook.sb
ln -sfn ~/dotfiles/codex/rules/review.rules ~/.codex/rules/review.rules
ln -sfn ~/dotfiles/codex/prompts/rams.md ~/.codex/prompts/rams.md
if [ ! -f ~/.codex/config.toml ]; then
    cp ~/dotfiles/codex/config.template.toml ~/.codex/config.toml
fi

ln -sfn ~/dotfiles/AGENTS.md ~/.pi/agent/AGENTS.md
ln -sfn ~/dotfiles/pi/settings.json ~/.pi/agent/settings.json
ln -sfn ~/dotfiles/pi/extensions/deepseek-execution-discipline.ts ~/.pi/agent/extensions/deepseek-execution-discipline.ts

# Restore portable bb settings and community plugins if bb is installed
if command -v bb >/dev/null 2>&1; then
    ~/dotfiles/bb/restore.sh
fi

# Install vim-plug
curl -fLo ~/.vim/autoload/plug.vim --create-dirs \
    https://raw.githubusercontent.com/junegunn/vim-plug/master/plug.vim
