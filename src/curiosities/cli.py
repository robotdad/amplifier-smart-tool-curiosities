"""Command line entry point for Curiosities."""

import asyncio
from collections.abc import Callable
import io
import json
from pathlib import Path
import sys
from threading import Event
from typing import Annotated, Any

from pydantic import TypeAdapter, ValidationError
import typer

# Typer 0.27 vendors Click, so a command that overrides Click's own hooks has to speak the vendored types.
from typer._click import Context, Parameter
from typer._coercion import bool_flag_type_descriptor
from typer.core import TyperCommand, TyperOption
from typer.models import CommandFunctionType

from curiosities import lib
from curiosities.core.skill import DISTRIBUTION
from curiosities.library.models import DiscoverRequest, ManageRequest, SaveRequest
from curiosities.schemas import DEFAULT_INTELLIGENCE_REASONING_EFFORT, AgentProvider, CuriositiesError, ReasoningEffort


class CapabilityCommand(TyperCommand):
    """Every capability answers `-h` with the generated summary and `--help` with its skill from the library."""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        kwargs["add_help_option"] = False
        super().__init__(*args, **kwargs)

    def get_params(self, ctx: Context) -> list[Parameter]:
        def short(ctx: Context, param: Parameter, value: bool) -> None:
            if value and not ctx.resilient_parsing:
                typer.echo(ctx.get_help())
                ctx.exit()

        def capability_skill(ctx: Context, param: Parameter, value: bool) -> None:
            if value and not ctx.resilient_parsing:
                typer.echo(lib.skill(self.name))
                ctx.exit()

        return [
            *super().get_params(ctx),
            TyperOption(
                param_decls=["-h"],
                type_descriptor=bool_flag_type_descriptor(),
                is_flag=True,
                is_eager=True,
                expose_value=False,
                callback=short,
                help="Terse summary of this capability.",
            ),
            TyperOption(
                param_decls=["--help"],
                type_descriptor=bool_flag_type_descriptor(),
                is_flag=True,
                is_eager=True,
                expose_value=False,
                callback=capability_skill,
                help="This capability's skill, for an agent about to call it.",
            ),
        ]


class SmartToolTyper(typer.Typer):
    """A Typer whose commands are CapabilityCommand by default, so a capability added later inherits the help split."""

    def command(
        self, *args: Any, cls: type[TyperCommand] | None = None, **kwargs: Any
    ) -> Callable[[CommandFunctionType], CommandFunctionType]:
        return super().command(*args, cls=cls or CapabilityCommand, **kwargs)


app = SmartToolTyper(
    no_args_is_help=True,
    pretty_exceptions_show_locals=False,
    # `-h` is the terse summary and `--help` is the skill, at both scopes. On the root, the callback's parameter
    # claims `--help` and Click drops a help option name a parameter already took, which leaves the generated
    # summary on `-h`; on a capability, CapabilityCommand splits the two itself.
    context_settings={"help_option_names": ["-h", "--help"]},
)


def _print_skill(value: bool) -> None:
    """Answer the root `--help` with the skill the library composes, leaving `-h` to Typer."""
    if value:
        typer.echo(lib.skill())
        raise typer.Exit()


def _print_version(value: bool) -> None:
    if value:
        typer.echo(f"{DISTRIBUTION} {lib.version()}")
        raise typer.Exit()


@app.callback()
def cli(
    version: Annotated[
        bool,
        typer.Option("--version", "-V", is_eager=True, callback=_print_version, help="Print the version and exit."),
    ] = False,
    help: Annotated[
        bool,
        typer.Option(
            "--help", is_eager=True, callback=_print_skill, help="This tool's skill, for an agent driving it."
        ),
    ] = False,
) -> None:
    """Collects, annotates and connects creative references, preserving what makes them useful across projects"""


@app.command()
def manifest() -> None:
    """Print the tool's manifest as JSON. Deterministic."""
    typer.echo(lib.load_manifest().model_dump_json(indent=2))


@app.command()
def list_intelligence_models() -> None:
    """Print the models the model-backed capabilities run on, with their reasoning efforts, as JSON. Deterministic."""
    typer.echo(lib.list_intelligence_models().model_dump_json(indent=2))


def _request(path: str) -> str:
    return sys.stdin.read() if path == "-" else Path(path).read_text(encoding="utf-8")


@app.command()
def collect(request: str, library: Path | None = None) -> None:
    """Retain a source or exact selection. Request is JSON file path, or - for stdin. Deterministic."""
    typer.echo(lib.collect(SaveRequest.model_validate_json(_request(request)), library).model_dump_json(indent=2))


@app.command()
def manage(request: str, library: Path | None = None) -> None:
    """Retrieve, annotate, configure and move a library. JSON request file or -. Deterministic."""
    typer.echo(
        json.dumps(
            lib.manage(ManageRequest.model_validate_json(_request(request)), library), indent=2, ensure_ascii=False
        )
    )


@app.command()
def discover(
    request: str,
    library: Path | None = None,
    model: str | None = None,
    agent_provider: str | None = None,
    reasoning_effort: str | None = DEFAULT_INTELLIGENCE_REASONING_EFFORT,
) -> None:
    """Search the library and curate supplied references. JSON request file or -. Model-backed; Amplifier Agent default."""
    result = asyncio.run(
        lib.discover(
            DiscoverRequest.model_validate_json(_request(request)),
            library,
            model=model,
            agent_provider=TypeAdapter(AgentProvider | None).validate_python(agent_provider),
            reasoning_effort=TypeAdapter(ReasoningEffort | None).validate_python(reasoning_effort),
        )
    )
    typer.echo(result.model_dump_json(indent=2))
    if result.status in {"blocked", "exhausted", "cancelled"}:
        raise typer.Exit(1)


@app.command()
def gallery(selection_id: str, selection_version: str, library: Path | None = None, port: int = 0) -> None:
    """Open a selected working set in an optional loopback gallery. Deterministic."""
    from curiosities.library.models import GalleryRequest

    view = lib.gallery(
        GalleryRequest(selection_id=selection_id, selection_version=selection_version, port=port), library
    )
    typer.echo(
        json.dumps({"url": view.url, "stop": "Ctrl+C", "actions": "Read manage actions to receive user feedback."})
    )
    try:
        Event().wait()
    except KeyboardInterrupt:
        pass
    finally:
        view.close()


def main() -> int:
    # A Windows console or pipe defaults to a legacy code page, which cannot encode much of what a tool prints.
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(encoding="utf-8")
    try:
        app()
    except (ValidationError, ValueError, OSError) as error:
        typer.echo(
            f"Invalid request or unavailable file: {error}. Check the capability --help and source paths.", err=True
        )
        return 1
    except CuriositiesError as error:
        typer.echo(error, err=True)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
