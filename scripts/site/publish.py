from hashlib import sha256
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from export import ORIGINS, PROJECT, SITE, derpy, epip, export


def git(directory, *args, capture=False):
    result = subprocess.run(["git", "-C", str(directory), *args], check=True,
                            stdout=subprocess.PIPE if capture else None)
    return result.stdout


def publish():
    origins = PROJECT / "unpacked" / ORIGINS / "Public" / ORIGINS
    for source in (origins, epip.SOURCE, derpy.SOURCE):
        if not source.is_dir():
            raise FileNotFoundError(f"Unpack this source before publishing: {source}")

    staging = (PROJECT / "result").resolve()
    if staging.parent != PROJECT:
        raise ValueError("The result directory must be inside this repository.")

    branch = "refs/heads/gh-pages"
    git(PROJECT, "fetch", "--no-tags", "origin", f"{branch}:refs/remotes/origin/gh-pages")
    with TemporaryDirectory(prefix=".ee-pages-", dir=staging) as folder:
        pages = Path(folder) / "site"
        git(PROJECT, "worktree", "add", "--detach", str(pages), "origin/gh-pages")
        try:
            assets = ("site.css", "site.js", "data.js")
            for name in ("index.html", "site.css", "site.js"):
                (pages / name).write_bytes((SITE / "dist" / name).read_bytes())
            git(pages, "rm", "-rq", "--ignore-unmatch", "--", "icons")
            export(pages)
            git(pages, "add", "--", *assets, "icons")

            index = pages / "index.html"
            html = index.read_text(encoding="utf-8")
            for asset in assets:
                published = git(pages, "show", f":{asset}", capture=True)
                version = sha256(published).hexdigest()[:12]
                html, count = re.subn(rf'(?<="){re.escape(asset)}(?:\?[^"]*)?(?=")',
                                     f"{asset}?v={version}", html)
                if count != 1:
                    raise ValueError(f"Expected one reference to {asset} in index.html, found {count}.")
            index.write_text(html, encoding="utf-8")
            git(pages, "add", "--", "index.html")

            if git(pages, "diff", "--cached", "--name-only", capture=True):
                git(pages, "diff", "--cached", "--stat")
                git(pages, "commit", "-m", "Update Epic Encounters reference site")
            git(pages, "push", "origin", f"HEAD:{branch}")
            revision = git(pages, "rev-parse", "HEAD", capture=True).decode().strip()
            print(f"Published gh-pages: {revision}")
        finally:
            git(PROJECT, "worktree", "remove", "--force", str(pages))


if __name__ == "__main__":
    publish()
