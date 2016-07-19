# coding=utf-8
from Products.Five.browser import BrowserView
from plone import api
from plone.app.blocks.interfaces import IBlocksTransformEnabled
from plone.memoize.view import memoize
from ploneintranet.layout.browser.grouped_search import GroupedSearchTile
from ploneintranet.search.interfaces import ISiteSearch
from quaive.app.taxonomy import _
from zope.component import getUtility
from zope.component.interfaces import ComponentLookupError
from zope.interface import implements
from zope.schema.interfaces import IVocabularyFactory

import logging

log = logging.getLogger(__name__)


class DocumentBrowserView(BrowserView):
    implements(IBlocksTransformEnabled)

    def __call__(self):
        self.vocabulary_name = self.request.get('vocabulary', 'taxonomy')
        try:
            factory = getUtility(IVocabularyFactory, self.vocabulary_name)
            self.vocabulary = factory(self.context)
        except ComponentLookupError:
            self.vocabulary = None
        return self.index()

    @property
    def term_id(self):
        term_id = self.request.get('term-id')
        if term_id:
            if term_id in self.vocabulary:
                return term_id

    def terms(self, vocabulary=None, path=None):
        if not self.term_id:
            return self.vocabulary
        else:
            if vocabulary is None:
                vocabulary = self.vocabulary
            if path == []:
                return vocabulary
            elif path is None:
                path = self.vocabulary.getTermPath(self.term_id)
            try:
                term = self.vocabulary.getTerm(path[0])
                return self.terms(vocabulary=vocabulary[term], path=path[1:])
            except KeyError:
                return []

    @property
    def breadcrumb(self):
        app_url = (
            self.context.absolute_url() +
            '/@@app-document-browser?vocabulary=' +
            self.vocabulary_name
        )
        if not self.term_id:
            return None
        else:
            term_path = self.vocabulary.getTermPath(self.term_id)
            if len(term_path) < 2:
                # A top level term
                return {'url': app_url, 'title': _(u'Document browser')}
            else:
                parent_term = term_path[-2]
                return {
                    'url': app_url + '&term-id=' + parent_term,
                    'title': parent_term,
                }

    @property
    def current_term(self):
        if self.term_id:
            return self.vocabulary.getTerm(self.term_id)

    @property
    def search_placeholder(self):
        term = self.current_term
        if term:
            return u"Search within '{}'".format(term.value)


class TaxonomySearchTile(GroupedSearchTile):

    @memoize
    def search_results(self):
        vocabulary_name = self.request.get('vocabulary', 'taxonomy')
        term_id = self.request.get('term-id')
        search_util = getUtility(ISiteSearch)
        if vocabulary_name not in search_util.facet_fields:
            log.error(
                'There is no search facet for the vocabulary named: {}'
                .format(vocabulary_name)
            )
            return []
        else:
            pt = api.portal.get_tool('portal_types')
            types = [
                t for t in pt.keys() if t not in self._types_not_to_search_for
            ]
            return search_util.query(
                filters={
                    'portal_type': types,
                    vocabulary_name: term_id,
                },
                step=9999,
            )
