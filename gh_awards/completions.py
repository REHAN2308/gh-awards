"""Shell completion scripts for gh-awards.

The scripts are small and static, which keeps them readable and means the
command works even when the package is installed in an unusual location.
"""

from __future__ import annotations

SHELLS = ("bash", "zsh", "powershell")

_BASH = r"""# bash completion for gh-awards
_gh_awards() {
    local cur prev words cword
    _init_completion || return
    local commands="list check completion"
    if [[ $cword -eq 1 ]]; then
        COMPREPLY=( $(compgen -W "$commands" -- "$cur") )
        return
    fi
    case "${words[1]}" in
        list)
            COMPREPLY=( $(compgen -W "--json --markdown --self-earnable --needs-others --tiered --help" -- "$cur") )
            ;;
        check)
            COMPREPLY=( $(compgen -W "--json --cache --config --token --help" -- "$cur") )
            ;;
        completion)
            COMPREPLY=( $(compgen -W "bash zsh powershell" -- "$cur") )
            ;;
    esac
}
complete -F _gh_awards gh-awards
"""

_ZSH = r"""#compdef gh-awards
_gh_awards() {
    local -a commands
    commands=(
      'list:list every badge and its tiers'
      'check:check measurable progress for a user'
      'completion:print a shell completion script'
    )
    _arguments -C '1:command:->command' '*::arg:->args'
    case $state in
      command)
        _describe 'command' commands
        ;;
      args)
        case $words[1] in
          list) _values 'option' '--json' '--markdown' '--self-earnable' '--needs-others' '--tiered' '--help' ;;
          check) _values 'option' '--json' '--cache' '--config' '--token' '--help' ;;
          completion) _values 'shell' bash zsh powershell ;;
        esac
        ;;
    esac
}
_gh_awards "$@"
"""

_POWERSHELL = r"""# PowerShell completion for gh-awards
Register-ArgumentCompleter -Native -CommandName gh-awards -ScriptBlock {
    param($wordToComplete, $commandAst, $cursorPosition)
    $commands = 'list', 'check', 'completion'
    $options = @{
        list = '--json', '--markdown', '--self-earnable', '--needs-others', '--tiered', '--help'
        check = '--json', '--cache', '--config', '--token', '--help'
        completion = 'bash', 'zsh', 'powershell'
    }
    $tokens = $commandAst.CommandElements
    if ($tokens.Count -le 2) {
        $candidates = $commands
    } else {
        $candidates = $options[$tokens[1].Value]
    }
    $candidates | Where-Object { $_ -like "$wordToComplete*" } | ForEach-Object {
        [System.Management.Automation.CompletionResult]::new($_, $_, 'ParameterValue', $_)
    }
}
"""

_SCRIPTS = {"bash": _BASH, "zsh": _ZSH, "powershell": _POWERSHELL}


def script_for(shell: str) -> str:
    """Return the completion script for ``shell``.

    Raises:
        ValueError: if ``shell`` is not supported.
    """

    try:
        return _SCRIPTS[shell]
    except KeyError:
        supported = ", ".join(SHELLS)
        raise ValueError(f"unsupported shell: {shell!r} (choose {supported})") from None
