import unittest
from unittest.mock import patch
from scripts import audit_public_coverage as coverage


class Coverage(unittest.TestCase):
    def test_pending_is_not_an_indexed_tool_or_an_automatic_pass(self):
        with patch.object(coverage,'actor_map',return_value={'a':'listed','b':'pending','c':'private'}), \
             patch.object(coverage,'verified_spec_actors',return_value={'pending','private'}), \
             patch.object(coverage,'store_items',side_effect=[[{'name':'listed'}], []]), \
             patch.object(coverage,'check_public_api',side_effect=lambda user, name: name == 'pending'):
            report=coverage.audit('test')
        self.assertEqual(report['direct_public_tools_pending_mcp_check'],['pending'])
        self.assertEqual(report['public_mcp_tools_not_agentic'],['listed'])
        self.assertEqual(report['mcp_tools_with_private_actors'],['private'])
        self.assertEqual(report['agentic_public_mcp_tool_count'],0)

