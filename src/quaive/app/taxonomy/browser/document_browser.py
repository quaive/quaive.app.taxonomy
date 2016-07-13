# coding=utf-8
from Products.Five.browser import BrowserView
from ploneintranet.search.interfaces import ISiteSearch
from quaive.app.taxonomy import _
from zope.component import getUtility
from zope.component.interfaces import ComponentLookupError
from zope.schema.interfaces import IVocabularyFactory

import logging

log = logging.getLogger(__name__)


class DocumentBrowserView(BrowserView):

    term_id = None

    def __call__(self):
        self.term_id = self.request.get('term-id')
        self.vocabulary_name = self.request.get('vocabulary', 'taxonomy')
        try:
            factory = getUtility(IVocabularyFactory, self.vocabulary_name)
            self.vocabulary = factory(self.context)
        except ComponentLookupError:
            self.vocabulary = None
        return self.index()

    @property
    def terms(self):
        if not self.term_id:
            return self.vocabulary
        elif self.term_id in self.vocabulary:
            term = self.vocabulary.getTerm(self.term_id)
            try:
                return self.vocabulary[term]
            except KeyError:
                []

    @property
    def search_results(self):
        search = getUtility(ISiteSearch)
        if self.vocabulary_name in search.facet_fields:
            return search.query(
                filters={self.vocabulary_name: self.term_id}, step=9999)
        else:
            log.error(
                'There is no search facet for the vocabulary named: {}'
                .format(self.vocabulary_name)
            )
            return []

    @property
    def breadcrumb(self):
        app_url = self.context.absolute_url() + '/@@app-document-browser'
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
                    'url': app_url + '?term-id=' + parent_term,
                    'title': parent_term,
                }

    @property
    def current_term(self):
        if self.term_id and self.term_id in self.vocabulary:
            return self.vocabulary.getTerm(self.term_id)

    def search_placeholder(self):
        term = self.current_term
        if term:
            return "Search within '{}'".format(term.value)
