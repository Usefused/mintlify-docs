"""Regression checks for reference metadata and example generation.

Run with Harnest's development Python: python scripts/test_harnest_reference.py.
Set HARNEST_SOURCE=/path/to/Harnest to also check pages rendered from real modules.
"""
import ast
from dataclasses import dataclass
import os
from pathlib import Path
import runpy
import tempfile
from typing import Annotated, Callable
import unittest

from pydantic import BaseModel, Field


class ReferenceTests(unittest.TestCase):
    def setUp(self):
        self.api = runpy.run_path(str(Path(__file__).with_name('generate-harnest-reference.py')))

    def test_description_precedence(self):
        """Curated details override docs, fields, interface contracts, and shared text."""
        api = self.api
        class Contract:
            __module__ = 'harnest.example'
            def fetch(self, item):
                pass
        class Store(Contract):
            def fetch(self, item):
                """Read a record.

                Args:
                    item: from docstring
                """
        api['SHARED']['params']['item'] = 'shared'
        api['INTERFACES'].append((Contract, 'harnest.example'))
        api['ALL_DETAILS']['harnest.example'] = {'Contract.fetch': {'params': {'item': 'interface'}}}
        api['PAGE_DETAILS'].update({'*.fetch': {'params': {'item': 'wildcard'}},
                                   'Store.fetch': {'params': {'item': 'curated'}}})
        def description():
            return api['details_for']('Store.fetch', Store.fetch, {'item': 'field'}, Store)[0]['item']
        self.assertEqual(description(), 'curated')
        api['PAGE_DETAILS'].pop('Store.fetch')
        self.assertEqual(description(), 'wildcard')
        api['PAGE_DETAILS'].clear()
        self.assertEqual(description(), 'from docstring')
        Store.fetch.__doc__ = None
        self.assertEqual(description(), 'field')
        self.assertEqual(api['details_for']('Store.fetch', Store.fetch, owner=Store)[0]['item'], 'interface')
        api['INTERFACES'].clear()
        self.assertEqual(api['details_for']('Store.fetch', Store.fetch, owner=Store)[0]['item'], 'shared')

    def test_stale_metadata_fails(self):
        """Unmatched shared keys, members, and wildcard parameters cannot disappear silently."""
        api = self.api
        def fetch(item):
            pass
        api['SHARED']['params']['removed'] = 'stale'
        with self.assertRaisesRegex(ValueError, 'match no rendered parameter'):
            api['validate_shared']()
        api['PAGE_DETAILS']['*.removed'] = {'params': {'item': 'stale'}}
        with self.assertRaisesRegex(ValueError, 'matches no rendered member'):
            api['validate_details']('harnest.example')
        api['PAGE_DETAILS'].clear()
        api['PAGE_DETAILS']['*.fetch'] = {'params': {'typo': 'stale'}}
        api['details_for']('Store.fetch', fetch)
        with self.assertRaisesRegex(ValueError, 'unknown parameters'):
            api['validate_details']('harnest.example')

    def test_yaml_duplicates_and_shared_aliases(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'details.yaml'
            path.write_text('one: &params\n  item: description\ntwo: *params\n')
            data = self.api['read_yaml'](path)
            self.assertEqual(data['one'], data['two'])
            path.write_text('one:\n  item: first\n  item: second\n')
            with self.assertRaisesRegex(ValueError, 'duplicate keys'):
                self.api['read_yaml'](path)

    def test_field_aliases_and_annotation_display(self):
        class Config(BaseModel):
            __module__ = 'harnest.example'
            path: Annotated[str, Field(alias='location', description='Storage location')]
        docs = self.api['class_field_docs'](Config, 'Config')
        self.assertEqual(docs['location'], 'Storage location')
        table = '\n'.join(self.api['properties'](Config, 'Config', 'harnest.example', docs, True))
        self.assertIn('| `path` | `str` | **Required** | Storage location |', table)
        self.assertNotIn('Annotated', table)

    def test_undescribed_property_is_reported(self):
        """A class may not be published with properties nobody explained."""
        @dataclass
        class Result:
            """A result."""

            score: float
        Result.__module__ = 'harnest.example'
        missing = self.api['properties'].__globals__['MISSING']
        missing.clear()
        self.api['properties'](Result, 'Result', 'harnest.example', {}, False)
        self.assertEqual(missing, ['harnest.example: Result.score'])
        missing.clear()
        self.api['properties'](Result, 'Result', 'harnest.example', {'score': 'From 0 to 1.'}, False)
        self.assertEqual(missing, [])

    def test_curated_explanation_replaces_docstring(self):
        def run():
            """Lower the target through the backend."""
        self.assertEqual(self.api['about']('run', run), 'Lower the target through the backend.')
        self.api['PAGE_DETAILS']['run'] = {'about': 'Starts the agent.'}
        self.assertEqual(self.api['about']('run', run), 'Starts the agent.')

    def test_property_text_describes_the_value(self):
        text = self.api['property_text']
        self.assertEqual(text('Return the name of the agent.'), 'The name of the agent.')
        self.assertEqual(text('Report whether the turn failed.'), 'Whether the turn failed.')

    def test_examples_show_decorators_but_not_placeholders(self):
        def wrap_call(value) -> Callable[..., object]:
            pass
        def decorator(function: Callable) -> Callable:
            pass
        def bind_arguments(function: Callable, args: tuple, kwargs: dict) -> dict:
            return kwargs
        self.assertFalse(self.api['is_decorator'](bind_arguments))
        self.assertFalse(self.api['is_decorator'](wrap_call))
        self.assertTrue(self.api['is_decorator'](decorator))
        plain = '\n'.join(self.api['callable_block'](bind_arguments, 'bind', 'harnest.example', {}, '', target='bind'))
        self.assertNotIn('function=...', plain)
        self.assertIn('@decorator', '\n'.join(self.api['callable_block'](decorator, 'decorator', 'harnest.example', {}, '', target='decorator')))
        code = 'result = function(' + ', '.join(f'argument_{i}=...' for i in range(12)) + ')'
        wrapped = self.api['wrap'](code)
        self.assertEqual(ast.dump(ast.parse(code)), ast.dump(ast.parse(wrapped)))
        self.assertLessEqual(len(wrapped.splitlines()), 7)


class SourceTests(unittest.TestCase):
    """Checks that need the real modules: HARNEST_SOURCE=/path/to/Harnest."""

    @classmethod
    def setUpClass(cls):
        source = os.environ.get('HARNEST_SOURCE')
        if not source:
            raise unittest.SkipTest('set HARNEST_SOURCE to check rendered modules')
        cls.api = runpy.run_path(str(Path(__file__).with_name('generate-harnest-reference.py')))
        cls.exports = cls.api['load_exports'](Path(source).resolve())
        cls.api['load_shared']()
        cls.api['load_all_details'](cls.exports)

    def page(self, module):
        return self.api['module_page'](module, self.exports[module])

    def test_returned_classes_describe_their_properties(self):
        """Objects readers receive need explanations as much as ones they create."""
        page = self.page('harnest.evals')
        section = page.split('\n## EvaluationResult\n')[1].split('\n## ')[0]
        self.assertIn('| `response_id` | `str` | ', section)
        self.assertNotIn('| — |\n', section)
        self.assertNotIn('<Accordion', page)

    def test_aliases_point_to_one_description(self):
        page = self.page('harnest.evals')
        self.assertIn('Another name for [`Event`](#event)', page)
        self.assertIn('### Event.sample', page)
        self.assertNotIn('### EvaluationEvent.sample', page)

    def test_stores_link_shared_contracts(self):
        page = self.page('harnest.store')
        self.assertIn('[`SessionStore`](/harnest/reference/api/session#sessionstore)', page)
        self.assertNotIn('### PostgresStore.begin_run', page)


if __name__ == '__main__':
    unittest.main()
