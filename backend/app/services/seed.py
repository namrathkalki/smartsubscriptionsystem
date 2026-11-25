DEFAULT_CATEGORIES = [
    ("Entertainment", "Streaming services, movies, games and digital entertainment"),
    ("Music", "Music streaming and audio services"),
    ("Education", "Online courses, learning platforms and educational tools"),
    ("Cloud Storage", "Cloud drives, backup and file storage services"),
    ("Software", "Software licenses, SaaS tools and productivity apps"),
    ("Shopping", "E-commerce memberships and retail subscriptions"),
    ("Fitness", "Gym memberships, fitness apps and wellness services"),
    ("Other", "Subscriptions that do not fit other categories"),
]


def seed_categories(db) -> None:
    from app.models.category import Category

    existing = {c.name for c in db.query(Category).all()}
    for name, description in DEFAULT_CATEGORIES:
        if name not in existing:
            db.add(Category(name=name, description=description))
    db.commit()
