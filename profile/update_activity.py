"""Build profile cards from GitHub's visible contribution calendar and repository language metadata.

No private source is fetched. Optional PRIVATE_METADATA_TOKEN is a fine-grained
read-only metadata token for the owner's selected repositories.
"""
import collections
import datetime as dt
import html
import json
import os
import pathlib
import urllib.parse
import urllib.request

API = "https://api.github.com"
OWNER = os.environ.get("GITHUB_REPOSITORY_OWNER", "AmirCodes-786")
TODAY = dt.datetime.now(dt.timezone.utc).date()
OUT = pathlib.Path("profile")
COLORS = ["#e5c07b", "#61afef", "#c678dd", "#e06c75", "#56b6c2", "#98c379", "#8c95a7"]
BG, TITLE, TEXT, GREEN, MUTED = "#1a1b27", "#70a5fd", "#c0caf5", "#9ece6a", "#a9b1d6"
FONT = "Segoe UI, Arial, sans-serif"

def api(path, token, body=None):
    url = API + path
    headers = {"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
               "User-Agent": "suhel-public-profile-cards", "Content-Type": "application/json"}
    data = None if body is None else json.dumps(body).encode()
    with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers), timeout=30) as resp:
        return json.load(resp), resp.headers.get("Link", "")

QUERY = """query($login: String!, $from: DateTime, $to: DateTime) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      contributionYears
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}"""

def collection(token, start=None, end=None):
    vars = {"login": OWNER, "from": start, "to": end}
    response, _ = api("/graphql", token, {"query": QUERY, "variables": vars})
    if response.get("errors") or not response.get("data", {}).get("user"):
        raise RuntimeError("GitHub did not return the contribution collection")
    c = response["data"]["user"]["contributionsCollection"]
    calendar = c["contributionCalendar"]
    days = {}
    for week in calendar["weeks"]:
        for day in week["contributionDays"]:
            date, n = dt.date.fromisoformat(day["date"]), day["contributionCount"]
            if not isinstance(n, int) or n < 0 or (date in days and days[date] != n):
                raise ValueError("Unexpected calendar values")
            days[date] = n
    if not isinstance(c["restrictedContributionsCount"], int) or not 0 <= c["restrictedContributionsCount"] <= calendar["totalContributions"]:
        raise ValueError("Unexpected restricted contribution count")
    # Only dates within the requested window; graph weeks may include padding.
    if start:
        days = {d: n for d, n in days.items() if dt.date.fromisoformat(start[:10]) <= d <= dt.date.fromisoformat(end[:10])}
    if sum(days.values()) != calendar["totalContributions"]:
        raise ValueError("Daily contributions do not match GitHub's aggregate")
    return c, days

def all_days(token, rolling):
    years = sorted(set(int(y) for y in rolling["contributionYears"] if 1970 <= int(y) <= TODAY.year))
    if not years:
        years = [TODAY.year]
    result = {}
    for y in years:
        end = min(TODAY, dt.date(y, 12, 31))
        _, days = collection(token, f"{y}-01-01T00:00:00Z", f"{end.isoformat()}T23:59:59Z")
        for d, n in days.items():
            if d in result:
                raise ValueError("Overlapping year ranges")
            result[d] = n
    return result

def streaks(days, today):
    active = sorted(d for d, n in days.items() if n > 0 and d <= today)
    best = run = 0
    previous = None
    for d in active:
        run = run + 1 if previous is not None and d - previous == dt.timedelta(days=1) else 1
        best = max(best, run)
        previous = d
    current = run if previous is not None and previous >= today - dt.timedelta(days=1) else 0
    return current, best

def esc(s):
    return html.escape(str(s), quote=True)

def label(x,y,s,color=TEXT,size=13,weight=400,anchor="start"):
    return f'<text x="{x}" y="{y}" fill="{color}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{esc(s)}</text>'

def svg(h, title, desc, body):
    return '\n'.join([f'<svg xmlns="http://www.w3.org/2000/svg" width="495" height="{h}" viewBox="0 0 495 {h}" role="img" aria-labelledby="t d">',
        f'<title id="t">{esc(title)}</title><desc id="d">{esc(desc)}</desc>',
        f'<rect width="495" height="{h}" rx="8" fill="{BG}"/>', *body, '</svg>', ''])

def write(name, content):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(content, encoding="utf-8")

def activity_cards(rolling, days, lifetime, today):
    count = sum(days.values())
    restricted = rolling["restrictedContributionsCount"]
    scope = "Public + anonymized private activity" if restricted else "Public activity; private counts unavailable"
    current, longest = streaks(lifetime, today)
    total = sum(lifetime.values())
    active = sum(1 for n in days.values() if n > 0)
    peak = max(days.values(), default=0)
    month = sum(n for d,n in days.items() if d.year == today.year and d.month == today.month)
    # Keep the contribution card and the original three-column layout.
    write("contributions.svg", svg(156, "Suhel's GitHub Activity", f"{count} contributions in the last year; {scope}.",
        [label(25,31,"Suhel's GitHub Activity",TITLE,19,600),
         '<circle cx="40" cy="70" r="14" fill="#33415e"/>',
         '<path d="M31 70h5l3-7 5 14 3-7h4" stroke="#9ece6a" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',
         label(65,66,"Contributions in the last year",TEXT,13),
         label(65,92,f"{count:,}",GREEN,28,700),
         label(25,119,scope,MUTED,11),
         label(25,139,f"GitHub contribution calendar · Checked {today.isoformat()}","#7884a4",10)]))
    streak_body = ['<path d="M165 38v91 M330 38v91" stroke="#414868" stroke-width="1"/>',
                   '<circle cx="247.5" cy="69" r="33" stroke="#70a5fd" stroke-width="3" fill="none"/>',
                   label(82.5,80,f"{total:,}",TITLE,27,700,"middle"),
                   label(82.5,108,"Total Contributions",TEXT,12,500,"middle"),
                   label(247.5,77,str(current),"#bb9af7",25,700,"middle"),
                   label(247.5,120,"Current Streak",TEXT,12,500,"middle"),
                   label(247.5,136,"days",MUTED,11,400,"middle"),
                   label(412.5,80,str(longest),TITLE,27,700,"middle"),
                   label(412.5,108,"Longest Streak",TEXT,12,500,"middle"),
                   label(412.5,124,"days",MUTED,11,400,"middle"),
                   label(247.5,155,scope,MUTED,10,400,"middle"),
                   label(247.5,171,f"All available calendar years · {today.isoformat()}","#7884a4",10,400,"middle")]
    write("streak.svg", svg(184,"GitHub contribution streak",f"All recorded contributions {total}; current streak {current} days; longest {longest} days.",streak_body))
    stats_body = [label(25,31,"Development Activity",TITLE,19,600)]
    for i,(key,val) in enumerate([("Active days (last year)",active),("Contributions this month",month),("Peak daily contributions (last year)",peak),("All-time contributions",total)]):
        y=62+30*i
        stats_body.extend([label(25,y,key,TEXT,13),label(468,y,f"{val:,}",GREEN,14,600,"end")])
    stats_body.extend([label(25,185,scope,MUTED,11),label(25,203,f"GitHub contribution calendar · {today.isoformat()}","#7884a4",10)])
    write("activity-stats.svg", svg(218,"Development Activity","Contribution activity from GitHub's calendar, including anonymized private contributions if visible.",stats_body))
    print(f"Calendar total={count}; all-time={total}; active days={active}; current streak={current}; longest={longest}; anonymized included={bool(restricted)}")

def list_repos(token, private):
    endpoint = "/user/repos?affiliation=owner&visibility=all&per_page=100" if private else f"/users/{urllib.parse.quote(OWNER)}/repos?type=owner&per_page=100"
    rows=[]
    # API returns at most 100 per page; check each page rather than silently truncating.
    for page in range(1,21):
        batch, _ = api(endpoint + f"&page={page}",token)
        if not isinstance(batch,list):
            raise ValueError("Unexpected repository response")
        rows.extend(batch)
        if len(batch)<100:
            break
    else:
        raise ValueError("Too many repositories to calculate safely")
    return [r for r in rows if r["owner"]["login"].lower()==OWNER.lower() and not r["fork"] and r["name"].lower()!=OWNER.lower() and (private or not r["private"])]

def language_card(public_token, private_token, today):
    token = private_token or public_token
    if private_token:
        me,_=api("/user",token)
        if me["login"].lower()!=OWNER.lower():
            raise RuntimeError("Metadata token does not belong to the profile owner")
    repos = list_repos(token,bool(private_token))
    tally=collections.Counter()
    private_count=sum(bool(repo["private"]) for repo in repos)
    for repo in repos:
        owner,name=repo["full_name"].split("/",1)
        languages,_=api(f"/repos/{urllib.parse.quote(owner)}/{urllib.parse.quote(name)}/languages",token)
        if not isinstance(languages,dict) or any(not isinstance(v,int) or v<0 for v in languages.values()):
            raise ValueError("Unexpected language metadata")
        tally.update(languages)
    top=tally.most_common()
    if len(top)>6:
        top=top[:6]+[("Other",sum(n for _,n in top[6:]))]
    total=sum(n for _,n in top)
    scope="Accessible public + private non-fork repositories" if private_count else "Public non-fork repositories only"
    body=[label(25,31,"Most Used Languages",TITLE,19,600)]
    x=25
    for i,(name,n) in enumerate(top):
        if total:
            w=445*n/total
            body.append(f'<rect x="{x:.2f}" y="51" width="{w:.2f}" height="12" rx="2" fill="{COLORS[i%len(COLORS)]}"/>')
            x+=w
        y=86+25*(i//2)
        xx=25+230*(i%2)
        body.append(f'<circle cx="{xx+4}" cy="{y-4}" r="4" fill="{COLORS[i%len(COLORS)]}"/>')
        body.append(label(xx+14,y,f"{name} {n/total*100:.1f}%" if total else name,TEXT,12))
    if not top:
        body.append(label(25,88,"No language byte data available",MUTED))
    bottom=108+25*((max(len(top),1)-1)//2)
    body.extend([label(25,bottom,scope,MUTED,10),
                 label(25,bottom+18,f"{len(repos)} project repos · GitHub language bytes · {today.isoformat()}","#7884a4",10)])
    write("languages.svg",svg(bottom+30,"Most Used Languages",f"Repository language byte totals. {scope}.",body))
    print(f"Language metadata: {len(repos)} owned non-fork repositories; private included={private_count>0}")

def main():
    gh=os.environ["GH_TOKEN"]
    rolling,days=collection(gh)
    lifetime=all_days(gh,rolling)
    activity_cards(rolling,days,lifetime,TODAY)
    metadata_token = os.environ.get("PRIVATE_METADATA_TOKEN", "")
    try:
        language_card(gh,metadata_token,TODAY)
    except Exception:
        if not metadata_token:
            raise
        print("Private language metadata unavailable; refreshing explicitly public-only chart instead.")
        language_card(gh,"",TODAY)

if __name__=="__main__":
    main()
