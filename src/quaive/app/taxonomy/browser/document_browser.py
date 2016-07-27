# coding=utf-8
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
from ploneintranet.workspace.browser.tiles.sidebar import Sidebar

import logging

log = logging.getLogger(__name__)


class DocumentBrowserView(Sidebar):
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

    def items(self):
        """
        This is called in the template and returns a list of dicts of items in
        the current context.
        It returns the items based on the selected grouping (and later may
        take sorting, archiving etc into account)
        """
        if self.vocabulary_name and self.term_id:
            query = {self.vocabulary_name: self.term_id}
        else:
            return []

        catalog = api.portal.get_tool("portal_catalog")
        sidebar_search = self.request.get('sidebar-search', None)
        if sidebar_search:
            query['SearchableText'] = '%s*' % sidebar_search
        results = self._extract_attrs(catalog.searchResults(query))

        #
        # 2. Prepare the results for display in the sidebar
        #

        # Each item must be a dict with at least the following attributes:
        # title, description, id, structural_type, content_type, dpi, url
        # where:
        #   * title, description and id are obvious
        #   * structural_type states if clicking the entry will open it in the
        #     sidebar or in the content area
        #   * content_type is a name for the type usable in css classes.
        #     see utils.TYPE_MAP for a map of plone types to design classes
        #   * dpi is the config that must go into the data-pat-inject attribute
        #     for proper injection
        #   * url is the url that should be called with all params and anchors

        items = []
        for item in results:
            # Do checks to set the right classes for icons and candy

            # Does the item have a description?
            # If so, signal that with a class.
            cls_desc = (
                'has-description' if item.get('description')
                else 'has-no-description'
            )

            ctype = self.item2ctype(item)

            cls = 'item %s %s %s' % (
                item.get('structural_type', 'group'), ctype, cls_desc)

            item['cls'] = cls
            item['mime-type'] = ''

            item['dpi'] = (
                "source: #document-body; "
                "target: #document-body; "
                "history: record;"
                "url: %s" % item['url']
            )
            items.append(item)

        return items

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
