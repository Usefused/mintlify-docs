"""Refresh public Python API pages from a trusted Harnest source checkout.

Use Harnest's development Python environment with threadify-sdk>=0.6.0,<0.7 installed.
  /path/to/Harnest/.venv/bin/python scripts/generate-harnest-reference.py /path/to/Harnest
Use --check to detect stale pages without writing them.

A class shows what it is for, how to import it, and one visible table with every
property: its type, default, and meaning. Functions and methods show their signature,
parameters, and what they return. Types link to the section that describes them.

Where the text comes from, highest priority first:
  harnest/reference/api-details/<module>.yaml   parameter and property descriptions, examples;
                                                `_params` covers a name across the whole page
  Harnest source                                docstrings and Pydantic field descriptions
  harnest/reference/api-details/_shared.yaml    meanings that are identical everywhere
  harnest/reference/api-details/_modules.yaml   summary, guides, and featured names per module
  harnest/reference/api-notes/<module>.md       handwritten notes at the top of a page

Generation fails when a class property has no description, when curated text no longer
matches a real symbol, or when an example does not parse or imports a missing name.
"""
from __future__ import annotations

import argparse
import ast
import builtins
import dataclasses
import enum
import importlib
import importlib.util
import inspect
import json
import keyword
from pathlib import Path
import re
import sys
import textwrap
import types
import typing

ROOT = Path(__file__).resolve().parents[1]
API = ROOT / 'harnest/reference/api'
NOTES = ROOT / 'harnest/reference/api-notes'
DETAILS = ROOT / 'harnest/reference/api-details'
EXTRA_EXPORTS = {
    'harnest.bundle': ['BundleError', 'BundleConventionError', 'BundleImportError',
        'BundleExportError', 'BundleDuplicateError', 'BundleSkillError', 'BundleEvalError',
        'EvalSuite', 'compile_agent', 'compile_app', 'compile_application',
        'compile_artifact', 'bundle_agent', 'discover_evals'],
    'harnest.orchestrator': ['AgentSource', 'Orchestrator', 'define_orchestrator'],
}
PUBLIC_NAMES: dict[str, str] = {}
# Dataclasses with only optional private fields that the guides construct directly.
# Their signatures hide the private parameters instead of hiding the constructor.
CONSTRUCTIBLE = {'harnest.durable.Agent', 'harnest.durable.Graph', 'harnest.agent.Agent', 'harnest.agent.AgentDefinition', 'harnest.graph.Graph', 'harnest.judges.DecisionJudge', 'harnest.skills.DecisionSkillSelector'}
# These facades are reached through public objects, not imported from internal modules.
NESTED_APIS = {
    'harnest.authoring': {
        'ProjectContext.files': ('harnest.authoring.context', 'ProjectFiles'),
        'ProjectContext.yaml': ('harnest.authoring.context', 'ProjectYAML'),
    },
    'harnest.context': {
        'SandboxHandle': ('harnest.context_sandboxes', 'SandboxHandle'),
    },
}



def slug(module: str) -> str:
    """Keep module routes stable independently of their display titles."""
    return module.removeprefix('harnest.').replace('.', '-')


def anchor(name: str) -> str:
    """Match Mintlify headings, which preserve underscores in Python names."""
    # Cron and its decorator need distinct IDs; dotted members use hyphens,
    # but replacing underscores would make links miss the rendered headings.
    return 'cron-decorator' if name == 'cron' else re.sub(r'[^a-z0-9_]+', '-', name.lower()).strip('-')


def prose(value: str) -> str:
    """Render Python docstrings as literal prose without interpreting MDX."""
    value = re.sub(r'``([^`]+)``', r'`\1`', value)
    value = re.sub(r':(?:class|func|meth|mod):`([^`]+)`', r'`\1`', value)
    parts = re.split(r'(```[\s\S]*?```|`[^`]*`)', value)
    # Code spans already protect MDX syntax; escaping them would show literal entities.
    return ''.join(part if part.startswith('`') else part.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('{', '&#123;').replace('}', '&#125;') for part in parts)


def display(value: object) -> str:
    """Normalize annotations and defaults without unstable object addresses."""
    # Pydantic dataclasses keep limits in a FieldInfo; readers need the default inside it.
    if type(value).__name__ == 'FieldInfo':
        value = value.default
        if isinstance(value, str):
            return repr(value)
    # Forward annotations are already source expressions, not string defaults.
    if isinstance(value, str):
        # Nested forward references keep their quotes in source; readers only need the type.
        return re.sub(r"(?<!Literal)\['([\w.]+(?: \| [\w.]+)*)'\]", r'[\1]', value)
    # Sets have hash-dependent repr ordering; sorted literals make regeneration stable.
    if isinstance(value, frozenset):
        return 'frozenset(' + repr(sorted(value)) + ')'
    text = repr(value)
    text = re.sub(r"<class '([^']+)'>", r'\1', text)
    text = re.sub(r'<function ([\w.]+) at 0x[\da-f]+>', r'\1', text)
    text = re.sub(r'<[^>]* at 0x[\da-f]+>', '...', text)
    text = text.replace('typing.', '').replace('NoneType', 'None').replace('<factory>', '...')
    text = re.sub(r'<built-in function (\w+)>', r'\1', text)
    text = re.sub(r'<([\w.]+): [^>]+>', r'\1', text)
    for original, public in sorted(PUBLIC_NAMES.items(), key=lambda item: -len(item[0])):
        text = text.replace(original, public)
    return text


def signature(value: object, name: str) -> str | None:
    """Format exact public parameters, hiding receiver and runtime internals."""
    try:
        sig = inspect.signature(value)
    # Some native exception and typing classes do not expose a signature.
    except (ValueError, TypeError):
        return None
    parts = []
    keyword_marker = False
    for param in sig.parameters.values():
        # Receivers and private runtime handles are not caller-supplied API options.
        if param.name in {'self', 'cls'} or param.name.startswith('_'):
            continue
        # Preserve keyword-only boundaries so examples cannot imply positional support.
        if param.kind == param.KEYWORD_ONLY and not keyword_marker:
            parts.append('*')
            keyword_marker = True
        prefix = {param.VAR_POSITIONAL: '*', param.VAR_KEYWORD: '**'}.get(param.kind, '')
        # A variadic positional argument already establishes the keyword-only boundary.
        if param.kind == param.VAR_POSITIONAL:
            keyword_marker = True
        item = prefix + param.name
        # Empty annotations must stay absent rather than becoming invented Any contracts.
        if param.annotation is not param.empty:
            item += ': ' + type_key(param.annotation)
        # String defaults need quotes, unlike string-valued forward annotations.
        if param.default is not param.empty:
            item += ' = ' + (repr(param.default) if isinstance(param.default, str) else display(param.default))
        parts.append(item)
        # Positional-only markers preserve the source call contract.
        if param.kind == param.POSITIONAL_ONLY:
            next_params = list(sig.parameters.values())
            index = next_params.index(param)
            if index + 1 == len(next_params) or next_params[index + 1].kind != param.POSITIONAL_ONLY:
                parts.append('/')
    result = name + '(' + ', '.join(parts) + ')'
    # Multi-line signatures stay readable on narrow reference panels.
    if len(result) > 100:
        result = name + '(\n    ' + ',\n    '.join(parts) + ',\n)'
    if sig.return_annotation is not sig.empty:
        result += ' -> ' + type_key(sig.return_annotation)
    # Private type names mean nothing to callers and cannot be imported.
    for private, public in SHARED['types'].items():
        if private.startswith('_'):
            result = re.sub(rf'(?<![\w.]){re.escape(private)}(?!\w)', lambda _: public, result)
    if inspect.iscoroutinefunction(value):
        result = 'async ' + result
    return result


def owned_type(value: object) -> bool:
    """Limit recursive inspection to Harnest-owned types and namespaces."""
    return getattr(value, '__module__', '').startswith('harnest')


SECTION = re.compile(r'^(Args|Arguments|Parameters|Returns|Yields|Example|Examples|Attributes|Raises):\s*$')
SECTION_NAMES = {'Arguments': 'Args', 'Parameters': 'Args', 'Yields': 'Returns', 'Examples': 'Example'}


def parse_doc(value: object) -> tuple[str, dict[str, str]]:
    """Split a Google-style docstring into prose and its structured sections."""
    text = inspect.cleandoc(getattr(value, '__doc__', '') or '')
    prose_lines: list[str] = []
    sections: dict[str, list[str]] = {}
    current = None
    for line in text.splitlines():
        match = SECTION.match(line)
        if match:
            current = SECTION_NAMES.get(match.group(1), match.group(1))
            sections[current] = []
            continue
        # A section continues through indented and blank lines; unindented text resumes prose.
        if current and (not line.strip() or line.startswith((' ', '\t'))):
            sections[current].append(line)
            continue
        current = None
        prose_lines.append(line)
    return '\n'.join(prose_lines).strip(), {k: textwrap.dedent('\n'.join(v)).strip() for k, v in sections.items()}


def doc_items(section: str) -> dict[str, str]:
    """Read `name: description` items, joining indented continuation lines."""
    items: dict[str, str] = {}
    name = None
    for line in section.splitlines():
        match = re.match(r'^\*{0,2}(\w+)(?:\s*\([^)]*\))?:\s*(.*)$', line)
        if match and not line.startswith((' ', '\t')):
            name = match.group(1)
            items[name] = match.group(2).strip()
        elif name and line.strip():
            items[name] = (items[name] + ' ' + line.strip()).strip()
    return items


def doc_example(section: str) -> str:
    """Accept fenced or indented example code from a docstring section."""
    fenced = re.search(r'```(?:python|py)?\n([\s\S]*?)```', section)
    return textwrap.dedent(fenced.group(1)).strip() if fenced else section.strip()


def description(value: object) -> str:
    """Avoid inherited built-in help masquerading as Harnest documentation."""
    return prose(parse_doc(value)[0])


def about(qualified: str, value: object) -> str:
    """Prefer a curated explanation; docstrings are written for Harnest contributors."""
    curated = (PAGE_DETAILS.get(qualified) or {}).get('about')
    if not curated and not parse_doc(value)[0]:
        MISSING.append(f'{qualified} (add `about` or a docstring)')
    return prose(curated) if curated else description(value)


def cell(value: str) -> str:
    """Keep table cells on one line without breaking the Markdown table."""
    return prose(' '.join(value.split())).replace('|', r'\|')


def code_cell(value: str) -> str:
    return '`' + value.replace('|', r'\|') + '`'


def hints(value: object) -> dict[str, object]:
    """Resolve postponed annotations when possible; never fail generation on them."""
    try:
        return typing.get_type_hints(value)
    # TYPE_CHECKING-only imports cannot always be resolved at documentation time.
    except Exception:
        return {}


def public_parameters(value: object) -> list[inspect.Parameter]:
    """Return the caller-supplied parameters that the signature block shows."""
    try:
        sig = inspect.signature(value)
    except (ValueError, TypeError):
        return []
    return [p for p in sig.parameters.values() if p.name not in {'self', 'cls'} and not p.name.startswith('_')]


def plain_type(annotation: object) -> object:
    """Drop Annotated validation metadata, which is noise in a parameter table."""
    while typing.get_origin(annotation) is typing.Annotated:
        annotation = typing.get_args(annotation)[0]
    return annotation


def type_cell(annotation: object, module: str) -> tuple[str, list[str]]:
    """Show a short type and link it to the section describing a Harnest class.

    A type naming one Harnest class becomes a link. For several, the cell stays plain
    and the extra links are returned so the description can carry them.
    """
    text = re.sub(r'^ClassVar\[(.*)\]$', r'\1', type_key(annotation))
    for private, public in SHARED['types'].items():
        if re.search(rf'(?<![\w.]){re.escape(private)}(?![\w])', text):
            text = re.sub(rf'(?<![\w.]){re.escape(private)}(?![\w])', lambda _: public, text)
            SHARED_USED.add(('types', private))
    text = re.sub(r'\bAny(?: \| Any)+\b', 'Any', text)
    # Literal choices are values, not type names.
    names = re.findall(r'(?<![\w.])[A-Za-z_]\w*', re.sub(r"'[^']*'", '', text))
    found = {name: link for name in dict.fromkeys(names) if (link := type_link(name, module))}
    if len(found) == 1:
        return f'[{code_cell(text)}]({next(iter(found.values()))})', []
    return code_cell(text), [f'[`{name}`]({link})' for name, link in found.items()]


def type_link(name: str, module: str) -> str | None:
    """Prefer this page, then the class's canonical page; ambiguous names stay unlinked."""
    owners = TYPE_OWNERS.get(name, [])
    if module in owners:
        return '#' + anchor(name)
    if len(owners) == 1:
        return f'/harnest/reference/api/{slug(owners[0])}#{anchor(name)}'
    return None


def described(text: str, links: list[str]) -> str:
    """Join a description with links to every Harnest type a union mentions."""
    result = cell(text)
    if links:
        result = (result + ' ' if result else '') + 'See ' + ', '.join(links) + '.'
    return result or '—'


def default_cell(param: inspect.Parameter) -> str:
    """Say whether a caller must supply a value, and what happens otherwise."""
    if param.kind in {param.VAR_POSITIONAL, param.VAR_KEYWORD}:
        return 'Optional'
    if param.default is param.empty:
        return '**Required**'
    text = repr(param.default) if isinstance(param.default, str) else display(param.default)
    # Sentinels mean "not passed"; their spelling is not a value callers can write.
    return 'Optional' if text in {'...', '<factory>'} or text.startswith('<') else code_cell(text)


def parameter_table(value: object, docs: dict[str, str], module: str) -> list[str]:
    """Show what each parameter takes, whether it is required, and what it does."""
    rows = []
    for param in public_parameters(value):
        prefix = {param.VAR_POSITIONAL: '*', param.VAR_KEYWORD: '**'}.get(param.kind, '')
        # Keyword-only is visible from `*` in the signature; positional-only is rare enough to label.
        kind = ' (positional-only)' if param.kind == param.POSITIONAL_ONLY else ''
        annotation, links = type_cell(param.annotation, module) if param.annotation is not param.empty else ('—', [])
        rows.append(f'| `{prefix}{param.name}`{kind} | {annotation} | {default_cell(param)} | {described(docs.get(param.name, ""), links)} |')
    return ['| Parameter | Type | Default | Description |', '|---|---|---|---|', *rows, ''] if rows else []


def check_example(code: str, where: str) -> None:
    """Fail on examples that do not parse or import names Harnest does not export."""
    try:
        tree = compile(code, where, 'exec', flags=ast.PyCF_ONLY_AST | ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
    except SyntaxError as error:
        raise ValueError(f'Example for {where} does not parse: {error}\n{code}') from error
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module and node.module.split('.')[0] in {'harnest', 'harnest_postgres', 'harnest_redis'}:
            # Generated agent namespaces (models, tools, ...) exist only inside a project.
            if node.module.startswith(('harnest.models', 'harnest.tools', 'harnest.lib')):
                continue
            loaded = importlib.import_module(node.module)
            for alias in node.names:
                if not hasattr(loaded, alias.name):
                    raise ValueError(f'Example for {where} imports missing name {node.module}.{alias.name}')


BAD_NAMES = set(keyword.kwlist) | set(dir(builtins)) | {'self', 'cls'}


def var_name(class_name: str) -> str:
    """Short instance name from a class name: InMemorySessionStore -> store."""
    words = re.findall(r'[A-Z]+(?=[A-Z][a-z]|\d|$)|[A-Z]?[a-z0-9]+', class_name) or [class_name]
    name = words[-1].lower()
    if name in BAD_NAMES or not name.isidentifier():
        name = '_'.join(word.lower() for word in words)
    return name + '_value' if name in BAD_NAMES else name


def wrap(code: str, width: int = 88) -> str:
    """Wrap long calls while keeping short arguments together."""
    lines = []
    for line in code.splitlines():
        match = re.match(r'^(\s*)(.*?\()(.*)(\)[^()]*)$', line)
        if len(line) <= width or not match or not match.group(3):
            lines.append(line)
            continue
        indent, opening, inner, closing = match.groups()
        parts = [part.strip() for part in re.split(r',\s*(?![^\[\]{}()]*[\]})])', inner) if part.strip()]
        # Pack arguments onto as few lines as fit, so long signatures stay compact.
        lines.append(indent + opening)
        current = ''
        for part in parts:
            candidate = (current + ' ' if current else '') + part + ','
            if current and len(indent) + 4 + len(candidate) > width:
                lines.append(f'{indent}    {current}')
                candidate = part + ','
            current = candidate
        lines += [f'{indent}    {current}', indent + closing]
    return '\n'.join(lines)


def call_args(value: object) -> str:
    """Required arguments only; `...` marks each value the reader supplies."""
    parts = []
    for param in public_parameters(value):
        if param.kind in {param.VAR_POSITIONAL, param.VAR_KEYWORD} or param.default is not param.empty:
            continue
        parts.append('...' if param.kind == param.POSITIONAL_ONLY else param.name + '=...')
    return ', '.join(parts)


def return_annotation(value: object) -> object:
    try:
        annotation = inspect.signature(value).return_annotation
    except (ValueError, TypeError):
        return inspect.Signature.empty
    return hints(value).get('return', annotation)


def result_name(value: object) -> str | None:
    """Name the returned value after its class, or skip assignment for None."""
    annotation = return_annotation(value)
    if annotation in (inspect.Signature.empty, None, type(None), 'None'):
        return None
    candidates = [annotation, *typing.get_args(annotation)] if typing.get_origin(annotation) in (typing.Union, types.UnionType) else [annotation]
    for candidate in candidates:
        if inspect.isclass(candidate) and candidate is not type(None) and owned_type(candidate):
            return var_name(candidate.__name__)
    return 'result'


def is_async(value: object) -> bool:
    return inspect.iscoroutinefunction(value) or inspect.iscoroutinefunction(getattr(value, '__call__', None))


def context_manager(value: object) -> str | None:
    """Detect @contextmanager/@asynccontextmanager helpers, which are used with `with`."""
    wrapped = getattr(value, '__wrapped__', None)
    if wrapped is not None and inspect.isasyncgenfunction(wrapped):
        return 'async with'
    if wrapped is not None and inspect.isgeneratorfunction(wrapped):
        return 'with'
    text = display(return_annotation(value)) if return_annotation(value) is not inspect.Signature.empty else ''
    if 'AsyncContextManager' in text:
        return 'async with'
    if 'ContextManager' in text:
        return 'with'
    return None


def is_decorator(value: object) -> bool:
    """Decorators return a callable wrapper or accept the decorated function first."""
    annotation = return_annotation(value)
    text = display(annotation) if annotation is not inspect.Signature.empty else ''
    first = next(iter(public_parameters(value)), None)
    takes_function = first is not None and first.name in {'function', 'func', 'fn'}
    # Callable[[F], F] is a decorator factory; Callable[..., Any] alone is just a wrapper.
    returns_function = 'Callable' in text or isinstance(annotation, typing.TypeVar)
    return 'Callable[[' in text or (takes_function and returns_function)


# Modules whose guides import the module and use attribute access: `@lifecycle.resource`.
MODULE_ACCESS = {'harnest.lifecycle': ('from harnest import lifecycle', 'lifecycle')}


def import_target(module: str, name: str) -> tuple[str, str]:
    """Import line and expression for a non-class export, following guide style."""
    if module in MODULE_ACCESS:
        line, prefix = MODULE_ACCESS[module]
        return line, prefix + '.' + name
    return f'from {module} import {name}', name


def handler_params(value: object, param: inspect.Parameter | None) -> str:
    """Name a decorated handler's arguments from a declared Callable[[A, B], R] type."""
    if param is None or param.annotation is param.empty:
        return ''
    annotation = hints(value).get(param.name, param.annotation)
    if isinstance(annotation, str):
        return ''
    if typing.get_origin(annotation) in (typing.Union, types.UnionType):
        annotation = next((a for a in typing.get_args(annotation) if a is not type(None)), annotation)
    args = typing.get_args(annotation)
    if typing.get_origin(annotation) is None or not args or not isinstance(args[0], list):
        return ''
    names = []
    for argument in args[0]:
        name = var_name(argument.__name__) if inspect.isclass(argument) else 'value'
        names.append(name if name not in names else f'{name}_{len(names)}')
    return ', '.join(names)


def use_lines(value: object, target: str) -> list[str]:
    """One use of a callable: a call, a decorator, or a context manager."""
    args = call_args(value)
    if is_decorator(value):
        params = public_parameters(value)
        first = params[0] if params else None
        function_first = first is not None and first.name in {'function', 'func', 'fn'}
        # Bare `@decorator` when the decorated function is the only required argument.
        required = [p for p in params[1:] if p.default is p.empty and p.kind not in {p.VAR_POSITIONAL, p.VAR_KEYWORD}]
        if function_first and not required:
            head = '@' + target
        else:
            head = f'@{target}({call_args(value) if not function_first else ", ".join(p.name + "=..." for p in required)})'
        return [head, f'def my_function({handler_params(value, first) if function_first else ""}):', '    ...']
    expr = f'{target}({args})'
    manager = context_manager(value)
    if manager:
        return [f'{manager} {expr}:', '    ...']
    if inspect.isasyncgenfunction(value):
        return [f'async for item in {expr}:', '    ...']
    if is_async(value):
        expr = 'await ' + expr
    name = result_name(value)
    return [f'{name} = {expr}' if name else expr]


def protocol_like(value: type) -> bool:
    return bool(getattr(value, '_is_protocol', False)) or inspect.isabstract(value)


# Exported names per class and the modules that describe each class name in full.
EXPORTS_OF: dict[object, list[tuple[str, str]]] = {}
TYPE_OWNERS: dict[str, list[str]] = {}
# Public callables that return each exported class: `TaskHandle` -> `TaskCallable.defer`.
RETURNED_BY: dict[str, list[tuple[str, str]]] = {}
MODULES: dict[str, dict] = {}


WILDCARDS_USED: set[str] = set()
PAGE_PARAMS_USED: set[str] = set()


# Curated details for the page being generated, and the names actually rendered.
PAGE_DETAILS: dict[str, dict] = {}
RENDERED: dict[str, object] = {}


# Descriptions shared across modules: api-details/_shared.yaml. Keys used during
# generation are recorded so unused (stale) entries fail the build.
SHARED: dict[str, dict] = {'params': {}, 'methods': {}, 'types': {}}
SHARED_USED: set[tuple[str, str]] = set()


def page_docs(names: list[tuple[str, object]]) -> dict[str, str]:
    """Descriptions from this page's `_params`, by name and then by name@type."""
    table = PAGE_DETAILS.get('_params') or {}
    docs = {}
    for name, annotation in names:
        for key in (name, name + '@' + type_key(annotation)):
            if key in table:
                docs[name] = table[key]
                PAGE_PARAMS_USED.add(key)
    return docs


def type_key(annotation: object) -> str:
    """Stable short type name for shared lookups: 'harnest.memory.MemoryScope' -> 'MemoryScope'."""
    text = display(plain_type(annotation)).strip('\'"')
    return re.sub(r'\b(?:[A-Za-z_]\w*\.)+([A-Za-z_]\w*)', r'\1', text)


def shared_docs(value: object, qualified: str) -> dict[str, str]:
    """Lowest-precedence descriptions: by parameter name, name@type, then method family."""
    docs: dict[str, str] = {}
    method = qualified.rsplit('.', 1)[-1]
    family = SHARED['methods'].get(method) or {}
    for param in public_parameters(value):
        for key in (param.name, param.name + '@' + type_key(param.annotation)):
            if key in SHARED['params']:
                docs[param.name] = SHARED['params'][key]
                SHARED_USED.add(('params', key))
        if param.name in family:
            docs[param.name] = family[param.name]
            SHARED_USED.add(('methods', method + '.' + param.name))
    return docs


# Every module's curated details, and the exported interfaces (protocols and
# abstract classes), so implementations reuse their interface's descriptions.
ALL_DETAILS: dict[str, dict] = {}
INTERFACES: list[tuple[type, str]] = []


def interface_methods(cls: type) -> set[str]:
    return {k for k, v in members(cls).items() if inspect.isfunction(v) and not k.startswith('_')}


def inherited_docs(owner: type | None, method: str) -> dict[str, str]:
    """Descriptions from interfaces that `owner` subclasses or structurally implements."""
    if owner is None:
        return {}
    docs: dict[str, str] = {}
    available = set(dir(owner))
    for interface, module in INTERFACES:
        if interface is owner:
            continue
        methods = interface_methods(interface)
        if method in methods and (issubclass(owner, interface) if not getattr(interface, '_is_protocol', False) else methods <= available):
            function = members(interface)[method]
            # The interface's own shared matches carry over even if the implementation's type is looser.
            docs.update(shared_docs(function, f'{interface.__name__}.{method}'))
            docs.update(doc_items(parse_doc(function)[1].get('Args', '')))
            docs.update((ALL_DETAILS.get(module, {}).get(f'{interface.__name__}.{method}') or {}).get('params') or {})
    return docs


def read_yaml(path: Path) -> dict:
    """Parse a details file, rejecting duplicate keys that YAML would silently overwrite."""
    import yaml

    class StrictLoader(yaml.SafeLoader):
        pass

    def mapping(loader: yaml.SafeLoader, node: yaml.MappingNode) -> dict:
        keys = [loader.construct_object(key) for key, _ in node.value]
        duplicates = sorted({key for key in keys if keys.count(key) > 1 and key != '<<'})
        if duplicates:
            raise ValueError(f'{path.name}: duplicate keys {duplicates}')
        return loader.construct_mapping(node)

    StrictLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, mapping)
    return yaml.load(path.read_text(), Loader=StrictLoader) or {}


def load_all_details(exports: dict[str, list[str]]) -> None:
    """Load every module's details and collect exported interfaces before rendering."""
    for module, names in exports.items():
        path = DETAILS / (slug(module) + '.yaml')
        ALL_DETAILS[module] = read_yaml(path) if path.exists() else {}
        loaded = importlib.import_module(module)
        for name in names:
            value = getattr(loaded, name)
            if inspect.isclass(value) and protocol_like(value) and not issubclass(value, BaseException):
                INTERFACES.append((value, module))


def load_shared() -> None:
    """Load shared descriptions, rejecting unknown sections."""
    path = DETAILS / '_shared.yaml'
    if path.exists():
        data = read_yaml(path)
        unknown = set(data) - {'params', 'methods', 'types'}
        if unknown:
            raise ValueError(f'_shared.yaml has unknown sections {sorted(unknown)}')
        SHARED['params'] = data.get('params') or {}
        SHARED['methods'] = data.get('methods') or {}
        SHARED['types'] = data.get('types') or {}


def validate_shared() -> None:
    """Every shared entry must describe at least one rendered parameter."""
    declared = {('params', key) for key in SHARED['params']}
    declared |= {('types', key) for key in SHARED['types']}
    declared |= {('methods', f'{method}.{param}') for method, params in SHARED['methods'].items() for param in params}
    unused = sorted(f'{kind}: {key}' for kind, key in declared - SHARED_USED)
    if unused:
        raise ValueError('_shared.yaml entries match no rendered parameter: ' + ', '.join(unused))


def details_for(qualified: str, value: object, field_docs: dict[str, str] | None = None, owner: type | None = None) -> tuple[dict[str, str], str]:
    """Merge parameter descriptions (curated wins) and pick a curated example."""
    _, sections = parse_doc(value)
    curated = PAGE_DETAILS.get(qualified) or {}
    # Module-level wildcard `*.method` covers every rendered `<anything>.method` on the page.
    wildcard_key = '*.' + qualified.rsplit('.', 1)[-1]
    wildcard = PAGE_DETAILS.get(wildcard_key) or {}
    if wildcard and '.' in qualified:
        WILDCARDS_USED.add(wildcard_key)
        curated = {**wildcard, **curated, 'params': {**(wildcard.get('params') or {}), **(curated.get('params') or {})}}
    shared = shared_docs(value, qualified) if callable(value) else {}
    inherited = inherited_docs(owner, qualified.rsplit('.', 1)[-1])
    page = page_docs([(p.name, p.annotation) for p in public_parameters(value)]) if callable(value) else {}
    params = {**shared, **page, **inherited, **(field_docs or {}), **doc_items(sections.get('Args', '')), **(curated.get('params') or {})}
    example = curated.get('example') or (doc_example(sections['Example']) if 'Example' in sections else '')
    RENDERED[qualified] = value
    return params, example.rstrip()


def example_block(qualified: str, example: str) -> list[str]:
    """Validate and show one authored example; readers should not have to expand it."""
    if not example:
        return []
    example = wrap(example)
    check_example(example, qualified)
    return ['```python Example', example, '```', '']


def returns_line(value: object, module: str) -> list[str]:
    """Link the Harnest class a call gives back, so readers can look up its properties."""
    annotation = return_annotation(value)
    if annotation in (inspect.Signature.empty, None, type(None), 'None'):
        return []
    try:
        declared = inspect.signature(value).return_annotation
    except (ValueError, TypeError):
        return []
    text, links = type_cell(declared, module)
    if text.startswith('['):
        return [f'Returns {text}.', '']
    return ['Returns ' + ', '.join(links) + '.', ''] if links else []


def callable_block(value: object, qualified: str, module: str, params: dict[str, str], example: str, *, importing: str | None = None, target: str | None = None) -> list[str]:
    """Render one function or method: signature, parameters, result, and example."""
    shown = signature(value, qualified) or qualified
    output = ['```python', *([importing, ''] if importing else []), shown, '```', '']
    output += parameter_table(value, params, module)
    output += returns_line(value, module)
    # A decorator's shape is not obvious from its signature, so show it even without authored code.
    if not example and target and is_decorator(value):
        example = '\n'.join([*([importing, ''] if importing else []), *use_lines(value, target)])
    return output + example_block(qualified, example)


def class_field_docs(value: type, qualified: str) -> dict[str, str]:
    """Describe properties from shared text, base classes, re-exports, then the class itself."""
    docs: dict[str, str] = {}
    for name, annotation, _ in field_rows(value):
        for key in (name, name + '@' + type_key(annotation)):
            if key in SHARED['params']:
                docs[name] = SHARED['params'][key]
                SHARED_USED.add(('params', key))
    docs.update(page_docs([(name, annotation) for name, annotation, _ in field_rows(value)]))
    for base in reversed(value.__mro__):
        if not owned_type(base):
            continue
        # `__doc__` is not inherited through vars(), so each class contributes only its own text.
        docs.update(doc_items(parse_doc(types.SimpleNamespace(__doc__=vars(base).get('__doc__')))[1].get('Attributes', '')))
        for name, model_field in getattr(base, 'model_fields', {}).items():
            if getattr(model_field, 'description', None):
                docs[name] = model_field.description
        for module, name in EXPORTS_OF.get(base, []):
            curated = ALL_DETAILS.get(module, {}).get(name) or {}
            docs.update(curated.get('params') or {})
            docs.update(curated.get('fields') or {})
    curated = PAGE_DETAILS.get(qualified) or {}
    docs.update(curated.get('params') or {})
    docs.update(curated.get('fields') or {})
    for name, model_field in getattr(value, 'model_fields', {}).items():
        if model_field.alias and name in docs:
            docs.setdefault(model_field.alias, docs[name])
    return docs


def load_details(module: str) -> None:
    """Load curated details for one module page."""
    import yaml

    PAGE_DETAILS.clear()
    RENDERED.clear()
    WILDCARDS_USED.clear()
    PAGE_PARAMS_USED.clear()
    path = DETAILS / (slug(module) + '.yaml')
    if path.exists():
        PAGE_DETAILS.update(read_yaml(path))


def validate_wildcard(module: str, qualified: str, entry: dict) -> None:
    """Reject wildcard details that silently miss every matching signature."""
    if set(entry) - {'params'}:
        raise ValueError(f'{module}: wildcard {qualified!r} can only set params')
    suffix = qualified[1:]
    names = {p.name for key, value in RENDERED.items() if key.endswith(suffix)
             for p in public_parameters(value)}
    unknown = set(entry.get('params') or {}) - names
    if unknown:
        raise ValueError(f'{module}: wildcard {qualified!r} documents unknown parameters {sorted(unknown)}')


def validate_details(module: str) -> None:
    """Reject curated entries that no longer match a rendered symbol, parameter, or field."""
    for qualified, entry in PAGE_DETAILS.items():
        entry = entry or {}
        if qualified == '_params':
            unused = sorted(set(entry) - PAGE_PARAMS_USED)
            if unused:
                raise ValueError(f'{module}: _params {unused} match nothing on the page')
            continue
        unknown = set(entry) - {'params', 'example', 'fields', 'about'}
        if unknown:
            raise ValueError(f'{module}: {qualified} has unknown detail keys {sorted(unknown)}')
        if qualified.startswith('*.'):
            if qualified not in WILDCARDS_USED:
                raise ValueError(f'{module}: wildcard {qualified!r} matches no rendered member')
            validate_wildcard(module, qualified, entry)
            continue
        if qualified not in RENDERED:
            raise ValueError(f'{module}: details name {qualified!r} is not a rendered public symbol')
        value = RENDERED[qualified]
        names = {p.name for p in public_parameters(value)}
        for name in entry.get('params') or {}:
            if name not in names:
                raise ValueError(f'{module}: {qualified} documents unknown parameter {name!r}')
        for name in entry.get('fields') or {}:
            if not inspect.isclass(value) or name not in field_names(value):
                raise ValueError(f'{module}: {qualified} documents unknown field {name!r}')


def field_rows(value: type) -> list[tuple[str, str, str]]:
    """List annotated public fields with dataclass defaults where available."""
    annotations = {}
    for base in reversed(value.__mro__):
        # Only Harnest fields belong to this reference; framework internals do not.
        if owned_type(base):
            annotations.update(getattr(base, '__annotations__', {}))
    defaults = {f.name: f for f in dataclasses.fields(value)} if dataclasses.is_dataclass(value) else {}
    model_fields = getattr(value, 'model_fields', {})
    rows = []
    for name, annotation in annotations.items():
        # Private persistence and runtime bindings are deliberately not public fields.
        if name.startswith('_'):
            continue
        default = '—'
        field = defaults.get(name)
        if field is not None:
            # Factories describe per-instance initialization without evaluating provider code.
            if field.default is not dataclasses.MISSING:
                default = repr(field.default) if isinstance(field.default, str) else display(field.default)
            elif field.default_factory is not dataclasses.MISSING:
                default = getattr(field.default_factory, '__name__', 'factory') + '()'
        # Pydantic removes field defaults from class attributes; read its declared field metadata.
        elif name in model_fields:
            model_field = model_fields[name]
            if model_field.default_factory is not None:
                default = getattr(model_field.default_factory, '__name__', 'factory') + '()'
            elif not model_field.is_required():
                default = repr(model_field.default) if isinstance(model_field.default, str) else display(model_field.default)
        else:
            declared = inspect.getattr_static(value, name, dataclasses.MISSING)
            # Descriptors are accessors rather than default field values.
            if declared is not dataclasses.MISSING and not inspect.isdatadescriptor(declared):
                default = repr(declared) if isinstance(declared, str) else display(declared)
        rows.append((name, display(plain_type(annotation)), default))
    return rows


def field_names(value: type) -> set[str]:
    return {name for name, _, _ in field_rows(value)}


FACTORY_DEFAULTS = {'tuple()': '()', 'dict()': '{}', 'list()': '[]', 'set()': 'set()', 'frozenset()': 'frozenset()'}


def constructor_names(value: type) -> dict[str, str]:
    """Map field names to constructor parameters, including Pydantic aliases."""
    names = {p.name: p.name for p in public_parameters(value)}
    for name, model_field in getattr(value, 'model_fields', {}).items():
        if model_field.alias in names:
            names[name] = model_field.alias
    return names


def property_default(value: type, name: str, default: str, constructible: bool) -> str:
    """Explain a property's starting value, or that Harnest fills it in."""
    if default in FACTORY_DEFAULTS:
        default = FACTORY_DEFAULTS[default]
    # A private or anonymous factory computes a value per instance, such as an ID or timestamp.
    elif re.fullmatch(r'(<lambda>|_\w+|factory)\(\)', default):
        return 'Generated'
    if not constructible:
        return '—' if default in {'—', '...'} else code_cell(default)
    if name not in constructor_names(value):
        return '—' if dataclasses.is_dataclass(value) and default == '—' else 'Read-only' if default == '—' else code_cell(default)
    return '**Required**' if default == '—' else code_cell(default)


def class_properties(value: type) -> dict[str, property]:
    """Computed public properties belong beside stored ones in the property table."""
    return {k: v for k, v in members(value).items() if isinstance(v, property)}


def property_text(text: str) -> str:
    """Describe a value, not the accessor: `Return the name` becomes `The name`."""
    text = re.sub(r'^(?:Returns?|Expose|Report|Get) (whether|the|a|an|one|every|all)\b', r'\1', text)
    return text[:1].upper() + text[1:]


MISSING: list[str] = []


def properties(value: type, name: str, module: str, docs: dict[str, str], constructible: bool) -> list[str]:
    """Describe every public property in one table; undescribed ones fail the build."""
    lines = []
    for field, annotation, default in field_rows(value):
        if not docs.get(field):
            MISSING.append(f'{module}: {name}.{field}')
        kind, links = type_cell(annotation, module)
        lines.append(f'| `{field}` | {kind} | {property_default(value, field, default, constructible)} | {described(docs.get(field, ""), links)} |')
    stored = field_names(value)
    for field, member in class_properties(value).items():
        if field in stored:
            continue
        text = docs.get(field) or property_text(' '.join(parse_doc(member.fget)[0].split()))
        details, _ = details_for(name + '.' + field, member.fget)
        if not text:
            MISSING.append(f'{module}: {name}.{field}')
        annotation = inspect.signature(member.fget).return_annotation
        kind, links = type_cell(annotation, module) if annotation is not inspect.Signature.empty else ('—', [])
        lines.append(f'| `{field}` | {kind} | Read-only | {described(text, links)} |')
    return ['| Property | Type | Default | Description |', '|---|---|---|---|', *lines, ''] if lines else []


def members(value: object) -> dict[str, object]:
    """Collect inherited Harnest members without running property accessors."""
    cls = value if inspect.isclass(value) else type(value)
    result = {}
    for base in reversed(cls.__mro__):
        # Built-in and dependency methods have their own reference documentation.
        if owned_type(base):
            result.update({k: v for k, v in vars(base).items() if not k.startswith('_') or (inspect.isclass(value) and k in {'__call__', '__enter__', '__exit__', '__aenter__', '__aexit__', '__iter__', '__aiter__'})})
    return result


CONTEXT_METHODS = {'__enter__', '__exit__', '__aenter__', '__aexit__'}


def member_blocks(value: object, name: str, module: str, target: str | None = None, depth: int = 0, skip: typing.Collection[str] = ()) -> list[str]:
    """Render methods and decorator namespaces without executing managed code."""
    output = []
    for member_name, member in members(value).items():
        if member_name in skip or member_name in CONTEXT_METHODS:
            continue
        qualified = name + '.' + member_name
        reach = f'{target}.{member_name}' if target else None
        if isinstance(member, (staticmethod, classmethod)):
            member = member.__func__
        # Computed properties appear in the class's property table.
        if isinstance(member, property):
            if not inspect.isclass(value):
                output += ['### ' + qualified, '', description(member.fget), '']
            continue
        if inspect.isfunction(member):
            params, example = details_for(qualified, member, owner=value if inspect.isclass(value) else None)
            output += ['### ' + qualified, '', about(qualified, member), '']
            output += callable_block(member, qualified, module, params, example, target=reach)
            continue
        # Decorator groups contain callable objects instead of ordinary methods.
        if depth < 2 and owned_type(type(member)) and not inspect.isclass(member) and not isinstance(member, enum.Enum):
            output += ['### ' + qualified, '', about(qualified, member), '']
            params, example = details_for(qualified, member)
            if callable(member):
                output += callable_block(member, qualified, module, params, example, target=reach)
            else:
                output += example_block(qualified, example)
            output += member_blocks(member, qualified, module, reach, depth + 1)
    return output


def shared_contracts(value: type, module: str, name: str) -> tuple[list[str], set[str]]:
    """Find methods already described by a parent class or an interface this class implements.

    Stores implement the same long contracts. Linking to one description keeps the
    methods that are specific to a class easy to find.
    """
    own, links, skip = members(value), [], set()
    parents = [base for base in value.__mro__[1:] if base in EXPORTS_OF]
    for base in parents:
        names = {n for n, m in members(base).items() if inspect.isfunction(m) and own.get(n) is m}
        # A few inherited methods, such as a hook's `next()`, are clearer in place.
        if len(names - skip) > 3:
            links.append(('Inherits from', base))
            skip |= names
    for interface, _ in INTERFACES:
        methods = interface_methods(interface)
        if interface is value or interface in parents or len(methods) < 3 or not methods <= set(own) or protocol_like(value):
            continue
        links.append(('Implements', interface))
        skip |= methods
    skip -= {key.rpartition('.')[2] for key in ALL_DETAILS.get(module, {}) if key.rpartition('.')[0] == name}
    output = []
    for verb in ('Inherits from', 'Implements'):
        found = [class_link(item, module) for kind, item in links if kind == verb]
        if found:
            output += [f'{verb} ' + ', '.join(dict.fromkeys(found)) + '. ' + ('See that page for the shared methods.' if len(found) == 1 else 'See those entries for the shared methods.'), '']
    return output, skip


def class_link(value: type, module: str) -> str:
    owner, name = canonical(value, module) or EXPORTS_OF[value][0]
    return f'[`{name}`]({"" if owner == module else "/harnest/reference/api/" + slug(owner)}#{anchor(name)})'


def call_shape(value: type, name: str) -> str:
    """Constructor call with defaults but no types, which the property table already lists."""
    parts, marker = [], False
    # Dataclass factories hide their value in the signature; the property table knows it.
    declared = {field: FACTORY_DEFAULTS[default] for field, _, default in field_rows(value) if default in FACTORY_DEFAULTS}
    for param in public_parameters(value):
        if param.kind == param.KEYWORD_ONLY and not marker:
            parts.append('*')
            marker = True
        prefix = {param.VAR_POSITIONAL: '*', param.VAR_KEYWORD: '**'}.get(param.kind, '')
        marker = marker or param.kind == param.VAR_POSITIONAL
        item = prefix + param.name
        if param.default is not param.empty:
            text = declared.get(param.name) or (repr(param.default) if isinstance(param.default, str) else display(param.default))
            item += '=' + (text if len(text) <= 40 and not text.startswith('<') else '...')
        parts.append(item)
    return wrap(f'{name}({", ".join(parts)})')


def returned_by(module: str, name: str) -> list[str]:
    """Point to the calls that produce an object readers receive rather than create."""
    links = []
    for owner, qualified in RETURNED_BY.get(module + '.' + name, []):
        parent, _, method = qualified.rpartition('.')
        # Link only to methods that have their own section.
        if parent and method in shared_contracts(getattr(importlib.import_module(owner), parent), owner, parent)[1]:
            continue
        if len(links) == 5:
            break
        page = '' if owner == module else f'/harnest/reference/api/{slug(owner)}'
        links.append(f'[`{qualified}`]({page}#{anchor(qualified)})')
    return ['**Returned by** ' + ', '.join(links) + '.', ''] if links else []


def class_block(module: str, name: str, value: type) -> list[str]:
    """Explain a class, its import, every property, an example, and its methods."""
    error = issubclass(value, BaseException)
    output = [('### ' if error else '## ') + name, '', about(name, value), '']
    private_fields = dataclasses.is_dataclass(value) and any(f.name.startswith('_') for f in dataclasses.fields(value)) and module + '.' + name not in CONSTRUCTIBLE
    constructible = not (private_fields or error or issubclass(value, enum.Enum) or protocol_like(value))
    docs = class_field_docs(value, name)
    params, example = details_for(name, value, docs)
    params = {**docs, **params}
    if error:
        base = next((b for b in value.__mro__[1:] if b is not object), None)
        public = [n for m, n in EXPORTS_OF.get(base, []) if m == module]
        output += [f'Subclass of [`{public[0]}`](#{anchor(public[0])}).' if public else f'Subclass of `{base.__name__}`.', '']
    else:
        shape = call_shape(value, name) if constructible and public_parameters(value) else ''
        output += ['```python', f'from {module} import {name}', *(['', shape] if shape else []), '```', '']
    if protocol_like(value) and not error:
        output += ['Interface: write a class with these methods and properties; you do not need to inherit from it.' if getattr(value, '_is_protocol', False) else 'Abstract base class: subclass it and implement its methods.', '']
    elif private_fields:
        output += ['Harnest creates this object for you.', '']
    output += returned_by(module, name)
    if issubclass(value, enum.Enum):
        output += ['| Member | Value |', '|---|---|', *[f'| `{k}` | `{v.value!r}` |' for k, v in value.__members__.items()], '']
    else:
        table = properties(value, name, module, params, constructible)
        stored = field_names(value) | {a for f, a in constructor_names(value).items() if f in field_names(value)} if constructible else set()
        extra = [p for p in public_parameters(value) if p.name not in stored] if constructible else []
        # Ordinary classes accept options that never become public properties.
        if extra:
            output += parameter_table(value, params, module)
        if table:
            output += table
    if '__aenter__' in members(value):
        output += ['Use it with `async with`. It closes when the block ends.', '']
    elif '__enter__' in members(value):
        output += ['Use it with `with`. It closes when the block ends.', '']
    output += example_block(name, example)
    if not error:
        contracts, skip = shared_contracts(value, module, name)
        output += contracts + member_blocks(value, name, module, skip=skip)
    return output


def symbol_blocks(module: str, name: str, value: object) -> list[str]:
    """Emit one public symbol with everything a reader needs to use it."""
    if inspect.isclass(value):
        return class_block(module, name, value)
    heading = ['## ' + ('cron decorator' if name == 'cron' else name), '']
    if inspect.ismodule(value):
        return heading + [f'See [`{value.__name__}`](/harnest/reference/api/{slug(value.__name__)}) for its exports.', '']
    params, example = details_for(name, value)
    line, target = import_target(module, name)
    if inspect.isroutine(value) or (callable(value) and owned_type(type(value)) and typing.get_origin(value) is None):
        output = heading + [about(name, value), '']
        output += callable_block(value, target, module, params, example, importing=line, target=target)
        return output + (member_blocks(value, name, module, target) if owned_type(type(value)) else [])
    if owned_type(type(value)):
        output = heading + [about(name, value), '', '```python', line, '```', ''] + example_block(name, example)
        # A shared instance has exactly the methods its class section describes.
        if type(value) in EXPORTS_OF:
            return output + [f'This is a ready-made {class_link(type(value), module)}. See that entry for its methods.', '']
        return output + member_blocks(value, name, module, target)
    # Plain values and aliases have no docstring; api-details supplies `about`.
    explanation = (PAGE_DETAILS.get(name) or {}).get('about')
    if not explanation:
        MISSING.append(f'{module}: {name} (add `about`)')
    shown = repr(value) if isinstance(value, str) else display(value)
    return heading + [prose(explanation or ''), '', '```python', line, '', name + ' = ' + shown, '```', ''] + example_block(name, example)


KINDS = ('Classes', 'Functions and decorators', 'Interfaces you implement', 'Types and constants', 'Errors')


def kind_of(value: object) -> str:
    """Group exports by how a reader uses them."""
    if inspect.isclass(value):
        if issubclass(value, BaseException):
            return 'Errors'
        if issubclass(value, enum.Enum):
            return 'Types and constants'
        return 'Interfaces you implement' if protocol_like(value) else 'Classes'
    if inspect.isroutine(value) or inspect.ismodule(value) or owned_type(type(value)):
        return 'Functions and decorators'
    return 'Types and constants'


def summary(name: str, value: object, module: str) -> str:
    """First sentence of a symbol's description, for the contents table."""
    place = canonical(value, module)
    if place and place != (module, name):
        return f'Another name for `{place[1] if place[0] == module else ".".join(place)}`.'
    if inspect.ismodule(value):
        return f'Module. See [`{value.__name__}`](/harnest/reference/api/{slug(value.__name__)}).'
    plain = not (inspect.isclass(value) or inspect.isroutine(value) or owned_type(type(value)))
    text = (PAGE_DETAILS.get(name) or {}).get('about') or ('' if plain else parse_doc(value)[0])
    text = ' '.join(text.split('\n\n')[0].split())
    return cell(re.split(r'(?<=[.!?])\s+(?=[A-Z`])', text)[0])


def canonical(value: object, module: str) -> tuple[str, str] | None:
    """Return where a re-exported class is described, or None when it is described here."""
    places = EXPORTS_OF.get(value, []) if inspect.isclass(value) or inspect.isroutine(value) else []
    if len(places) < 2:
        return None
    chosen = next((place for place in places if place[1] in (MODULES.get(place[0]) or {}).get('canonical', [])), None)
    chosen = chosen or next((place for place in places if place[0] == getattr(value, '__module__', '') and place[1] == getattr(value, '__name__', '')), places[0])
    return chosen


def index_exports(exports: dict[str, list[str]]) -> None:
    """Record where every class is described and which calls return it."""
    for module, names in exports.items():
        loaded = importlib.import_module(module)
        for name in names:
            value = getattr(loaded, name)
            if inspect.isclass(value) or inspect.isroutine(value):
                EXPORTS_OF.setdefault(value, []).append((module, name))
            # Type aliases such as `RunStatus` have their own section to link to.
            elif not inspect.ismodule(value) and not owned_type(type(value)):
                TYPE_OWNERS.setdefault(name, []).append(module)
    for value, places in EXPORTS_OF.items():
        owner = canonical(value, '') or places[0]
        if inspect.isclass(value):
            for module, name in places:
                TYPE_OWNERS.setdefault(name, [])
                if owner[0] not in TYPE_OWNERS[name]:
                    TYPE_OWNERS[name].append(owner[0])
    for module, names in exports.items():
        loaded = importlib.import_module(module)
        for name in names:
            value = getattr(loaded, name)
            place = canonical(value, module)
            if place and place != (module, name):
                continue
            if inspect.isfunction(value):
                note_return(value, module, name)
            elif inspect.isclass(value) and not issubclass(value, BaseException):
                for member_name, member in members(value).items():
                    function = member.__func__ if isinstance(member, (classmethod, staticmethod)) else member
                    if inspect.isfunction(function):
                        note_return(function, module, f'{name}.{member_name}', owner=value)


def note_return(function: object, module: str, qualified: str, owner: type | None = None) -> None:
    """Remember a callable that returns an exported class, ignoring its own factories."""
    annotation = return_annotation(function)
    pending = [annotation]
    while pending:
        item = pending.pop()
        pending.extend(a for a in typing.get_args(item) if not isinstance(a, (str, list)))
        if inspect.isclass(item) and item is not owner and item in EXPORTS_OF:
            place = canonical(item, module) or EXPORTS_OF[item][0]
            entry = (module, qualified)
            bucket = RETURNED_BY.setdefault('.'.join(place), [])
            if entry not in bucket:
                bucket.append(entry)


def load_exports(source: Path) -> dict[str, list[str]]:
    """Use the release snapshot and explicitly scoped compiler entry points."""
    sys.path.insert(0, str(source / 'src'))
    for path in sorted((source / 'packages').glob('*/src')):
        sys.path.insert(0, str(path))
    exports = json.loads((source / 'tests/fixtures/public-api.json').read_text())
    exports.pop('harnest')
    exports.update(EXTRA_EXPORTS)
    # Official extensions normally load into an agent's generated namespace. Load
    # only these trusted bundled definitions; never start their external services.
    for name in ('threadify',):
        module = 'harnest.extensions.' + name
        directory = source / 'official-extensions' / name
        spec = importlib.util.spec_from_file_location(
            module, directory / 'extension.py', submodule_search_locations=[str(directory)],
        )
        loaded = importlib.util.module_from_spec(spec)
        sys.modules[module] = loaded
        spec.loader.exec_module(loaded)
        exports[module] = list(loaded.__all__)
    for module, names in exports.items():
        loaded = importlib.import_module(module)
        # Fail instead of silently publishing an incomplete or outdated module inventory.
        if module not in EXTRA_EXPORTS and set(loaded.__all__) != set(names):
            raise ValueError(f'Public export snapshot differs from source: {module}')
        for name in names:
            value = getattr(loaded, name)
            original = getattr(value, '__module__', '') + '.' + getattr(value, '__qualname__', name)
            PUBLIC_NAMES.setdefault(original, module + '.' + name)
    load_modules(exports)
    index_exports(exports)
    return exports


def load_modules(exports: dict[str, list[str]]) -> None:
    """Require a summary for every module so no page opens without saying what it is for."""
    MODULES.clear()
    MODULES.update(read_yaml(DETAILS / '_modules.yaml'))
    if set(MODULES) != set(exports):
        raise ValueError(f'_modules.yaml must list every public module: {sorted(set(MODULES) ^ set(exports))}')
    for module, entry in MODULES.items():
        unknown = set(entry) - {'category', 'summary', 'guides', 'start', 'canonical'}
        missing = {name for name in [*entry.get('start', []), *entry.get('canonical', [])] if name not in exports[module]}
        if unknown or missing or not entry.get('summary') or not entry.get('category'):
            raise ValueError(f'_modules.yaml {module}: unknown keys {sorted(unknown)}, missing exports {sorted(missing)}')


def module_page(module: str, names: list[str]) -> str:
    """Combine handwritten contracts with generated API details in one page."""
    loaded = importlib.import_module(module)
    load_details(module)
    info = MODULES[module]
    lines = ['---', f'title: "{module}"', f'sidebarTitle: "{module}"', 'description: ' + json.dumps(info['summary']), 'icon: "code"', '---', '', '{/* Generated by scripts/generate-harnest-reference.py. Edit API notes, api-details, or source docstrings, then regenerate. */}', '']
    guides = info.get('guides') or {}
    if guides:
        lines += ['<Tip>', '  New to this feature? Start with the guide: ' + ', '.join(f'[{title}]({href})' for title, href in guides.items()) + '.', '</Tip>', '']
    start = info.get('start', [])
    # Lead with what most readers came for; contracts and plumbing follow by kind.
    groups = {'Most used': list(start)}
    groups |= {kind: [name for name in names if name not in start and kind_of(getattr(loaded, name)) == kind] for kind in KINDS}
    lines += ['## Contents', '']
    for kind, members_of in groups.items():
        if members_of:
            lines += [f'| {kind} | Purpose |', '|---|---|']
            lines += [f'| [`{name}`](#{anchor(name)}) | {summary(name, getattr(loaded, name), module) or "—"} |' for name in members_of]
            lines += ['']
    # Notes follow the contents so readers first see what the page offers.
    notes = NOTES / (slug(module) + '.md')
    if notes.exists():
        lines += [notes.read_text().strip(), '']
    for kind, members_of in groups.items():
        if kind == 'Errors' and members_of:
            lines += ['## Errors', '']
        for name in members_of:
            value = getattr(loaded, name)
            place = canonical(value, module)
            # One full description per class; every other spelling points at it.
            if place and place != (module, name):
                page = '' if place[0] == module else f'/harnest/reference/api/{slug(place[0])}'
                label = place[1] if place[0] == module else '.'.join(place)
                lines += [('### ' if kind == 'Errors' else '## ') + name, '', f'Another name for [`{label}`]({page}#{anchor(place[1])}). Both refer to the same object.', '']
                continue
            lines += symbol_blocks(module, name, value)
    for name, (owner, class_name) in NESTED_APIS.get(module, {}).items():
        value = getattr(importlib.import_module(owner), class_name)
        # A named sandbox lookup returns a handle; documenting that type avoids
        # suggesting that execute is a method on the registry itself.
        access = 'context.sandboxes["name"]' if name == 'SandboxHandle' else name
        _, example = details_for(name, value)
        lines += ['## ' + name, '', about(name, value), '', 'Get it from `' + access + '`. You cannot import this type.', '', *example_block(name, example)]
        lines += member_blocks(value, name, module)
    validate_details(module)
    return '\n'.join(lines).rstrip() + '\n'


def overview(exports: dict[str, list[str]]) -> str:
    """Route readers to a module by feature, the same grouping as the guides."""
    lines = ['---', 'title: "Python API reference"', 'sidebarTitle: "Overview"', 'description: "Every public Harnest class, function, and decorator, grouped by feature."', 'icon: "code"', '---', '',
        'Look up an import, a property, or a return type here. Each module page starts with what the module is for, links to its guide, then describes every class with all of its properties.', '',
        'If you have not used a feature before, read its [guide](/harnest/overview#choose-a-capability) first. The guides show the files you create and how they work together.', '',
        '## How to read a page', '',
        '| You see | It means |', '|---|---|',
        '| **Required** | You must pass this value. |',
        '| A default value | Harnest uses it when you leave the argument out. |',
        '| Read-only | Harnest computes the value. You can read it but not set it. |',
        '| Generated | Harnest creates the value for each object, such as an ID or timestamp. |',
        '| `async` in a signature | Call it with `await`. |',
        '| Interface | Write your own class with the same methods, such as a custom store. |', '']
    categories: dict[str, list[str]] = {}
    for module in MODULES:
        categories.setdefault(MODULES[module]['category'], []).append(module)
    for category, modules in categories.items():
        lines += ['## ' + category, '', '| Module | Use it to |', '|---|---|']
        lines += [f'| [`{module}`](/harnest/reference/api/{slug(module)}) | {cell(MODULES[module]["summary"])} |' for module in modules]
        lines += ['']
    lines += ['## Outside this reference', '', 'Methods that a Harnest class inherits from ADK, LangGraph, or Pydantic belong to those libraries. Official extension modules such as `harnest.extensions.threadify` are importable after you install the extension in your agent project.', '', 'See [Python imports and compatibility](/harnest/build/python-imports#public-api-stability) for API stability and editor setup.', '']
    return '\n'.join(lines)


def main() -> None:
    """Refresh only generated pages, or fail a read-only freshness check."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    exports = load_exports(args.source.resolve())
    load_shared()
    load_all_details(exports)
    pages = {slug(module) + '.mdx': module_page(module, names) for module, names in sorted(exports.items())}
    validate_shared()
    if MISSING:
        raise SystemExit('Describe these properties in api-details or the Harnest source:\n  ' + '\n  '.join(MISSING))
    pages['overview.mdx'] = overview(exports)
    stale = []
    for name, content in pages.items():
        path = API / name
        if not path.exists() or path.read_text() != content:
            stale.append(name)
            # Check mode must never modify the documentation checkout.
            if not args.check:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content)
    print(f'{len(pages)} API pages; {len(stale)} ' + ('stale' if args.check else 'updated'))
    if args.check and stale:
        raise SystemExit(', '.join(stale))


if __name__ == '__main__':
    main()
