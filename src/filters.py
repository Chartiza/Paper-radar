def match_topics(title, abstract, topics_config):
    text = f"{title or ''} {abstract or ''}".lower()

    matches = []

    for topic_name, topic_info in topics_config.items():

        primary_keywords = topic_info.get("primary_keywords", [])
        secondary_keywords = topic_info.get("secondary_keywords", [])

        primary_matches = []
        secondary_matches = []

        # Check primary keywords
        for keyword in primary_keywords:
            if keyword.lower() in text:
                primary_matches.append(keyword)

        # Must have at least one primary match
        if not primary_matches:
            continue

        # Check secondary keywords
        for keyword in secondary_keywords:
            if keyword.lower() in text:
                secondary_matches.append(keyword)

        # Must ALSO have at least one secondary match
        if not secondary_matches:
            continue

        matches.append(
            {
                "topic": topic_name,
                "primary_matches": primary_matches,
                "secondary_matches": secondary_matches,
            }
        )

    return matches