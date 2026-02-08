"""Site builder — orchestrates data fetching, template rendering, and file output."""

import os
import shutil
from datetime import datetime

import jinja2

import github_api
import blog_processor


def build_site(username, token, output_dir, blog_dir):
    """Build the complete static portfolio site."""
    print(f"Fetching profile for {username}...")
    profile = github_api.fetch_profile(username, token)

    print("Fetching repositories...")
    repos = github_api.fetch_repos(username, token)

    print("Fetching recent activity...")
    events = github_api.fetch_events(username, token)

    language_stats = github_api.compute_language_stats(repos)
    featured_repos = github_api.top_repos(repos, n=6)
    activity_feed = github_api.format_events(events, limit=10)
    total_stars = sum(r.get("stargazers_count", 0) for r in repos)

    blog_posts = []
    if os.path.isdir(blog_dir):
        print("Processing blog posts...")
        blog_posts = blog_processor.process_blog_dir(blog_dir)
        if blog_posts:
            print(f"  Found {len(blog_posts)} post(s).")

    context = {
        "profile": profile,
        "repos": featured_repos,
        "language_stats": language_stats,
        "language_colors": github_api.LANGUAGE_COLORS,
        "default_color": github_api.DEFAULT_LANGUAGE_COLOR,
        "activity": activity_feed,
        "blog_posts": blog_posts,
        "total_stars": total_stars,
        "generated_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
    }

    # Create output directories
    os.makedirs(output_dir, exist_ok=True)
    os.makedirs(os.path.join(output_dir, "blog"), exist_ok=True)

    # Set up Jinja2
    template_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates")
    env = jinja2.Environment(
        loader=jinja2.FileSystemLoader(template_dir),
        autoescape=True,
    )

    # Render index page
    print("Rendering site...")
    index_tmpl = env.get_template("index.html")
    _write(os.path.join(output_dir, "index.html"), index_tmpl.render(**context))

    # Render blog pages
    if blog_posts:
        blog_index_tmpl = env.get_template("blog_index.html")
        _write(
            os.path.join(output_dir, "blog", "index.html"),
            blog_index_tmpl.render(posts=blog_posts, profile=profile,
                                   blog_posts=blog_posts, generated_at=context["generated_at"]),
        )
        post_tmpl = env.get_template("blog_post.html")
        for post in blog_posts:
            _write(
                os.path.join(output_dir, "blog", post["slug"] + ".html"),
                post_tmpl.render(post=post, profile=profile,
                                 blog_posts=blog_posts, generated_at=context["generated_at"]),
            )

    # Copy static assets
    _copy_static(output_dir)
    print(f"Site written to {output_dir}/")


def _write(path, content):
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def _copy_static(output_dir):
    static_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
    for filename in os.listdir(static_dir):
        src = os.path.join(static_dir, filename)
        if os.path.isfile(src):
            shutil.copy2(src, os.path.join(output_dir, filename))
