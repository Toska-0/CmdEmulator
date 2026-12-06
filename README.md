# CMDemu

A Windows CMD-style command-line environment for Linux.

CMDemu installs as the \`cmdemu\` command and launches from your existing Linux terminal.

## Install

Requirements: Python 3 and curl.

\`\`\`bash
curl -fsSL https://raw.githubusercontent.com/Toska-0/CmdEmulator/main/install.sh | bash
\`\`\`

If your shell cannot find \`cmdemu\`, add the local binary directory to PATH:

\`\`\`bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
\`\`\`

For Zsh, put the same export line in \`~/.zshrc\`.

Then launch:

\`\`\`bash
cmdemu
\`\`\`

## Compatibility modes

CMDemu has two backends:

- **Wine backend:** If Wine is installed, CMDemu starts Wine's \`cmd.exe\`. This provides the broadest available compatibility with CMD built-ins, Windows command-line programs, and batch files. It is not Microsoft's native Windows binary, and Wine compatibility can differ from Windows.
- **Native Linux fallback:** If Wine is absent, CMDemu starts its built-in CMD-like shell. It implements common commands such as \`dir\`, \`cd\`, \`echo\`, \`type\`, \`copy\`, \`move\`, \`del\`, \`mkdir\`, \`rmdir\`, \`ren\`, \`set\`, \`path\`, \`tree\`, \`where\`, \`whoami\`, \`hostname\`, \`date\`, and \`time\`. Unknown commands are attempted as Linux executables.

The native fallback is **not** a complete reimplementation of Windows CMD. CMD depends on Windows APIs, filesystem semantics, environment variables, console behavior, and Windows executables; a Linux-only clone cannot honestly guarantee every original CMD command. Install Wine to use the much more compatible backend.

Force native mode even when Wine is installed:

\`\`\`bash
cmdemu --native
\`\`\`

## Install Wine

Use your distribution's package manager. Examples:

Debian / Ubuntu:
\`\`\`bash
sudo dpkg --add-architecture i386
sudo apt update
sudo apt install wine
\`\`\`

Fedora:
\`\`\`bash
sudo dnf install wine
\`\`\`

Arch Linux:
\`\`\`bash
sudo pacman -S wine
\`\`\`

After installing Wine, run \`cmdemu\` again.

## Uninstall

\`\`\`bash
rm -f ~/.local/bin/cmdemu
rm -rf ~/.local/share/cmdemulator
\`\`\`

If you installed into a custom \`XDG_DATA_HOME\`, remove \`$XDG_DATA_HOME/cmdemulator\` instead.

## License

MIT. See [LICENSE](LICENSE).
