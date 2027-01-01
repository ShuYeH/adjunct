from adjunct import discoverfeeds, fixtureutils


def test_discover_feeds(fixture_app):
    feeds = discoverfeeds.discover_feeds(f"{fixture_app}discoverfeeds")
    # Note: feeds are returned in priority order.
    assert feeds == [
        {"type": "application/atom+xml", "title": "Atom", "href": f"{fixture_app}feeds/atom"},
        {"type": "application/rss+xml", "title": "RSS", "href": f"{fixture_app}feeds/rss"},
    ]


def test_discover_feeds_anchors(fixture_app):
    feeds = discoverfeeds.discover_feeds(f"{fixture_app}discoveranchorfeeds")
    # Note: feeds are returned in priority order.
    assert feeds == [
        {"type": "application/atom+xml", "title": "Atom Feed", "href": f"{fixture_app}feeds/atom"},
        {"type": "application/rdf+xml", "title": "RDF Feed", "href": f"{fixture_app}feed.rdf"},
        {"type": "application/rss+xml", "title": "RSS Feed", "href": f"{fixture_app}feeds/rss"},
        {"type": "application/rss+xml", "title": "RSS Feed", "href": f"{fixture_app}feeds/rss.xml"},
    ]


def test_ignore_links_without_a_feed_type(fixture_app):
    assert discoverfeeds.discover_feeds(f"{fixture_app}meta") == []


def test_combine_header_and_html_feeds(monkeypatch):
    response = fixtureutils.make_fake_http_response(
        headers=[
            ("Content-Type", "text/html"),
            ("Link", '</styles>; rel="preload"; type="text/css"'),
            ("Link", '</next>; rel="next"; type="application/rss+xml"'),
            ("Link", '</news>; rel="Alternate"; type="Application/RSS+XML"; title="News"'),
        ],
        body=(
            '<link href="news" rel="alternate" type="application/rss+xml">'
            '<link href="atom" rel="feed" type="application/atom+xml">'
        ),
    )
    monkeypatch.setattr("urllib.request.urlopen", lambda *_args, **_kwargs: response)

    assert discoverfeeds.discover_feeds("https://example.org/") == [
        {"href": "https://example.org/atom", "type": "application/atom+xml"},
        {"href": "https://example.org/news", "type": "application/rss+xml", "title": "News"},
    ]
