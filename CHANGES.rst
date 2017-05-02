Changelog
=========


1.2.1 (unreleased)
------------------

- Nothing changed yet.


1.2.0 (2017-05-02)
------------------

- Decorate the app view with IAppView
  [ale]


1.1.7 (2016-12-01)
------------------

- Nothing changed yet.


1.1.6 (2016-11-21)
------------------

- Nothing changed yet.


1.1.5 (2016-11-17)
------------------

- Fix sidebar search injection [deroiste]
- Sidebar Search: search by partial taxonomy terms [deroiste]


1.1.4 (2016-10-24)
------------------

- Nothing changed yet.


1.1.3 (2016-10-14)
------------------

- Adapt to new App structure. All parameters come from the App now,
  not the request
- Adapt to changed search / proto view in ploneintranet

1.1.2 (2016-09-09)
------------------

- Nothing changed yet.


1.1.1 (2016-09-08)
------------------

- Nothing changed yet.


1.1 (2016-09-08)
----------------

- Sort grouped results by title
- Add search grouping by workspace and author
- sidebar-search: use solr instead of the catalog
  The normal Sidebar view uses the catalog, presumably to avoid the delay
  caused by asynchronous indexing with solr.
- sidebar-search: handle unicode vocab terms
- Add the option to configure a separate vocab index
  This allows the search index to have a different id from the
  vocabulary. It's configured on the app_parameters e.g.
  {'vocabulary_index': 'someidx'}
- Also search by vocab terms
- Implement sidebar search
  Design: quaive/ploneintranet.prototype#272
- Updated to app objects
  Also, the vocabulary does not need to be passed as a GET parameter any
  more, since it is now defined in the app_parameters.
- Include documents in the sidebar, implement search
- Improved testing, better handling of values


1.0a1 (2016-07-16)
------------------

- Initial release.
  [pilz]
