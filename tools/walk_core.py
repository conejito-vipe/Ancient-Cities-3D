"""Puts tools/walk_core.js into a viewer page: replaces the page's own ground and wall tests and the move step. Idempotent; run by build_site.py for every city."""
import os, re
JS = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "walk_core.js"), encoding="utf-8").read()


def inject(html):
    if "function stepWalk(" not in html: return html
    def sub(pat, new, s, flags=re.S):
        s, n = re.subn(pat, lambda m: new, s, count=1, flags=flags); assert n == 1, "walk core: pattern missing: " + pat[:40]; return s
    if "// ---- walk core" in html: return sub(r"// ---- walk core.*?// ---- end of walk core\n", JS, html)
    html = sub(r"function groundAt\(.*?\n}\n", JS, html); html = sub(r"function blocked\(.*?\n}\n", "", html)
    html = sub(r"const tryMove = .*?tryMove\(0, tz\); }", "walkMove(p, tx, tz, dt);", html)
    return sub(r"rc\.set\(from, dir\); rc\.far = dist; const hit = rc\.intersectObjects\(solids, false\)\[0\];\s*if \(hit && hit\.distance < dist\) to\.copy\(from\)\.addScaledVector\(dir, Math\.max\(0\.5, hit\.distance - 0\.3\)\);", "const hd = nearRay(from, dir, dist + 0.3), cd = Math.max(0.35, Math.min(dist, hd - 0.3)); to.copy(from).addScaledVector(dir, cd); avatar.visible = cd > 0.8;", html)
