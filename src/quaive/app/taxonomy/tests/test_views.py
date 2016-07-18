# -*- coding: utf-8 -*-
from plone import api
from plone.app.testing import TEST_USER_NAME
from quaive.app.taxonomy.testing import QUAIVE_APP_TAXONOMY_INTEGRATION_TESTING
from unittest2 import TestCase
from zope.component import getMultiAdapter
from zope.component import getUtility
from zope.schema.interfaces import IVocabularyFactory
from plone.app.testing import login


class TaxonomyViewsTestBase(TestCase):

    layer = QUAIVE_APP_TAXONOMY_INTEGRATION_TESTING

    def setUp(self):
        self.portal = self.layer['portal']
        self.request = self.layer['request']

        self.view = getMultiAdapter(
            (self.portal, self.request), name='app-document-browser')
        self.view.vocabulary_name = 'testvocab'
        factory = getUtility(IVocabularyFactory, self.view.vocabulary_name)
        self.view.vocabulary = factory(self.portal)
        self.doc1 = api.content.create(
            self.portal, 'Document', id='one', testvocab='1')
        self.doc1_1 = api.content.create(
            self.portal, 'Document', id='one_dot_one', testvocab='1.1')


class TestDocumentBrowserView(TaxonomyViewsTestBase):

    def test_default_terms(self):
        self.assertEqual(self.view.terms, self.view.vocabulary)

    def test_sub_terms(self):
        self.request['term-id'] = '1'
        self.assertEqual(
            self.view.terms, self.view.vocabulary[self.view.current_term])

    def test_default_breadcrumb(self):
        self.assertEqual(self.view.breadcrumb, None)

    def test_first_level_breadcrumb(self):
        self.request['term-id'] = '1'
        self.assertEqual(
            self.view.breadcrumb, {
                'url': (
                    'http://nohost/plone/@@app-document-browser'
                    '?vocabulary=testvocab'
                ),
                'title': u'Document browser'
            }
        )

    def test_second_level_breadcrumb(self):
        self.request['term-id'] = '1.1'
        self.assertEqual(
            self.view.breadcrumb, {
                'url': (
                    'http://nohost/plone/@@app-document-browser'
                    '?vocabulary=testvocab&term-id=1'
                ),
                'title': '1'
            }
        )


class TestTaxonomySearchTile(TaxonomyViewsTestBase):

    def setUp(self):
        super(TestTaxonomySearchTile, self).setUp()
        self.tile = getMultiAdapter(
            (self.portal, self.request), name='grouped_taxonomy_search.tile')

    def test_top_level_search_results(self):
        login(self.portal, TEST_USER_NAME)
        self.request['term-id'] = '1'
        self.request['vocabulary'] = 'testvocab'
        self.assertTrue(self.tile.search_results().total_results == 1)
        result_obj = self.tile.search_results().results.next().getObject()
        self.assertEqual(result_obj, self.doc1)

    def test_second_level_search_results(self):
        login(self.portal, TEST_USER_NAME)
        self.request['term-id'] = '1.1'
        self.request['vocabulary'] = 'testvocab'
        self.assertTrue(self.tile.search_results().total_results == 1)
        result_obj = self.tile.search_results().results.next().getObject()
        self.assertEqual(result_obj, self.doc1_1)
