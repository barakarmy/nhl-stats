# NHL stats – lapas/fantasy/celvedis.py: How to start /getting-started (kopš v1.1.83).
# Ceļvedis iesācējam: 3 soļi (punkti, komanda, ikdiena), kura lapa kam domāta, galvenie jēdzieni, krāsas un čipi, saīsinājumi A–Z, BUJ.
# Saīsinājumu paskaidrojumi ņemti no FAN_KOL_PASK / FAN_STATUSA_PASK (fantasy_kopigie.py) – tabulās un šeit tie paši teksti.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

FAN_GD_CSS = """<style>
.fn-gd-soli { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; margin: 4px 0 6px; }
@media (max-width: 900px) { .fn-gd-soli { grid-template-columns: 1fr; } }
.fn-gd-sol { background: var(--d-galva); border: 1px solid var(--d-b); border-radius: 18px; padding: 16px 18px; box-shadow: var(--d-kart-ena); }
.fn-gd-nr { width: 30px; height: 30px; border-radius: 10px; display: grid; place-items: center; font: 800 15px 'Inter', sans-serif;
  background: rgba(34,211,238,.16); color: var(--d-c); margin-bottom: 10px; }
.fn-gd-sol h4 { margin: 0 0 6px !important; padding: 0 !important; font-size: 16px !important; font-weight: 800 !important; color: var(--d-t) !important; }
.fn-gd-sol p, .fn-gd-sol li, .fn-gd-t p, .fn-gd-t li { font-size: 14px; line-height: 1.55; color: var(--d-d); margin: 0 0 6px; }
.fn-gd-sol ul, .fn-gd-t ul { margin: 4px 0 0; padding-left: 18px; }
.fn-gd-sol b, .fn-gd-t b { color: var(--d-t); }
.fn-gd-sol code, .fn-gd-t code { font-size: 12.5px; padding: 1px 5px; border-radius: 6px; background: rgba(148,163,184,.14); color: var(--d-t); }
.fn-gd-lapas { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
@media (max-width: 900px) { .fn-gd-lapas { grid-template-columns: 1fr; } }
.fn-gd-l { border: 1px solid var(--d-b); border-radius: 14px; padding: 12px 14px; background: rgba(148,163,184,.05); }
.fn-gd-l .g { font-size: 10.5px; font-weight: 800; letter-spacing: .12em; text-transform: uppercase; color: var(--d-c); }
.fn-gd-l .n { font-size: 15px; font-weight: 800; color: var(--d-t); margin: 2px 0 4px; }
.fn-gd-l .a { font-size: 13.5px; line-height: 1.5; color: var(--d-d); }
.fn-gd-l .k { font-size: 12.5px; color: var(--d-t); margin-top: 6px; } .fn-gd-l .k::before { content: "When: "; color: var(--d-c); font-weight: 700; }
.fn-gd-v { display: grid; grid-template-columns: minmax(110px, auto) minmax(0, 1fr); gap: 8px 14px; align-items: start; font-size: 14px; }
.fn-gd-v > dt { font-weight: 800; color: var(--d-t); white-space: nowrap; }
.fn-gd-v > dd { margin: 0; color: var(--d-d); line-height: 1.5; }
.fn-gd-v > dt .fn-op, .fn-gd-v > dt .fn-ro, .fn-gd-v > dt .fn-pl { margin-right: 4px; }
.fn-gd-gl { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0 28px; }
@media (max-width: 900px) { .fn-gd-gl { grid-template-columns: 1fr; } }
.fn-gd-gl > div { display: grid; grid-template-columns: 92px minmax(0, 1fr); gap: 10px; padding: 8px 0; border-bottom: 1px solid var(--d-b); font-size: 13.5px; }
.fn-gd-gl b { color: var(--d-t); } .fn-gd-gl span { color: var(--d-d); line-height: 1.45; }
.fn-gd-gl > .fn-gd-gr { display: block; grid-column: 1 / -1; border: 0; padding: 0; font-size: 11px; font-weight: 800; letter-spacing: .14em;
  text-transform: uppercase; color: var(--d-c); margin: 16px 0 2px; }
@media (max-width: 640px) {
  .fn-gd-v { grid-template-columns: 1fr; gap: 2px; } .fn-gd-v > dd { margin-bottom: 10px; } .fn-gd-v > dt { white-space: normal; }
  .fn-gd-gl > div { grid-template-columns: 76px minmax(0, 1fr); } }
.fn-gd-pad { background: rgba(34,211,238,.07); border: 1px solid var(--d-b); border-radius: 14px; padding: 12px 14px; font-size: 14px; color: var(--d-t); margin: 10px 0 4px; }
</style>"""

# saīsinājumi pa grupām (teksti tabulās – FAN_KOL_PASK; šeit papildināti ar pozīcijām un vārtsargu punktiem)
FAN_GD_SAISIN = [
    ("Positions & lineup slots", [
        ("C", "Center."), ("LW", "Left wing."), ("RW", "Right wing."), ("F", "Forward slot – any C, LW or RW can play here."),
        ("D", "Defenseman."), ("G", "Goalie."), ("UTIL", "Utility slot – any skater (forward or defenseman)."),
        ("BE", "Bench – players there score no points that day."), ("IR", "Injured reserve slot – an injured player there does not take a roster spot."),
    ]),
    ("Skater stats", [
        ("GP", FAN_KOL_PASK["GP"]), ("G", FAN_KOL_PASK["G"]), ("A", FAN_KOL_PASK["A"]), ("PPP", FAN_KOL_PASK["PPP"]),
        ("SHP", "Shorthanded points – goals and assists while his team is a man down."), ("SOG", FAN_KOL_PASK["SOG"]),
        ("HIT", FAN_KOL_PASK["HIT"]), ("BLK", FAN_KOL_PASK["BLK"]), ("+/-", "Plus / minus – goals for minus goals against while he is on the ice (5v5 and shorthanded)."),
        ("PIM", "Penalty minutes."), ("TOI", FAN_KOL_PASK["TOI"]), ("ΔTOI", FAN_KOL_PASK["ΔTOI"]),
    ]),
    ("Goalie stats", [
        ("GS", FAN_KOL_PASK["GS"]), ("W", FAN_KOL_PASK["W"]), ("OTL", "Overtime / shootout losses."), ("GA", "Goals against."),
        ("SV", "Saves."), ("SV %", FAN_KOL_PASK["SV %"]), ("GAA", FAN_KOL_PASK["GAA"]), ("SO", FAN_KOL_PASK["SO"]),
        ("Start share", FAN_KOL_PASK["Start share"]), ("Proj starts", FAN_KOL_PASK["Proj starts"]),
    ]),
    ("Fantasy numbers", [
        ("FP", "Fantasy points – stats × the points your league gives for them (Scoring button)."),
        ("FP/G", FAN_KOL_PASK["FP/G"]), ("Proj", FAN_KOL_PASK["Proj"]), ("Rost %", FAN_KOL_PASK["Rost %"]), ("7d", FAN_KOL_PASK["7d"]),
        ("Starts", FAN_KOL_PASK["Starts"]), ("Bench", FAN_KOL_PASK["Bench"]), ("Light", FAN_KOL_PASK["Light"]),
        ("ROS", "Rest of season – from today to the end of the regular season."), ("ROS FP/G", FAN_KOL_PASK["ROS FP/G"]),
        ("ROS pts", FAN_KOL_PASK["ROS pts"]), ("Luck adj.", FAN_KOL_PASK["Luck adj."]),
        ("B2B", "Back-to-back – the team also played the day before: tired legs and very often the backup goalie starts."),
        ("8 GP", "Small sample – the player has fewer than 15 games this season, so his FP/G can be inflated by one good week."),
    ]),
    ("Luck & underlying numbers", [
        ("xG", FAN_KOL_PASK["xG"] + " Shows how many goals his chances were worth."), ("ixG/60", FAN_KOL_PASK["ixG/60"]),
        ("G − xG", FAN_KOL_PASK["G − xG"]), ("Sh %", FAN_KOL_PASK["Sh %"]), ("PDO", FAN_KOL_PASK["PDO"]),
    ]),
    ("Injury status", [(k, v) for k, v in FAN_STATUSA_PASK.items()]),
]


def lapa_fan_celvedis():
    e = _html.escape
    fan_galva("How to start", "New here? Three steps to set up your team, what every page is for, and what all the abbreviations mean.", ligas=False)
    st.markdown(FAN_GD_CSS, unsafe_allow_html=True)

    # ---- 1. trīs soļi (v1.1.120 – pēc tā, kā lapa strādā tagad)
    st.markdown('<div class="fn-sar-v">Set up in 3 steps</div>', unsafe_allow_html=True)
    p = FAN_PUNKTI_NOKL
    g = FAN_GPUNKTI_NOKL
    st.markdown(
        '<div class="fn-gd-soli">'
        '<div class="fn-gd-sol"><div class="fn-gd-nr">1</div><h4>Add your team</h4>'
        '<p>Open <b>My team</b> → <b>Team settings</b> and pick one of two ways:</p><ul>'
        '<li><b>ESPN league</b> – paste your league\'s address from the browser (or just the number after <code>leagueId=</code>) and press '
        '<b>Connect</b>. Then tap which team is yours. Roster, lineup slots, scoring and which players are taken in your league load by '
        'themselves.</li>'
        '<li>The ESPN league must be <b>public</b>: League → Settings → Basic settings → "Make league viewable to public" → Yes.</li>'
        '<li><b>Enter roster by hand</b> (Yahoo, Sleeper, Fantrax, private leagues) – search players by name, or type a team (e.g. '
        '<code>rangers</code>) to see its whole roster and tap yours – or tap <b>Paste from your league page</b>: open your team on '
        'Yahoo or Fantrax, select all (Ctrl+A), copy and paste it, and we find the players in the text. Then set the lineup slots your '
        'league has (C, LW, RW, F, D, UTIL, G, bench). After adds, drops or trades paste the page again (the card reminds you after '
        '3 days).</li></ul>'
        '<p>When everything is set, the settings close. The league card at the top of <b>My team</b> shows when your roster was read and where '
        'your settings are kept – <b>☁ Synced</b> (Pro: the same team on all your devices) or <b>Saved in this browser</b>. The gear button '
        '(<b>Team settings</b>) opens them again.</p>'
        '</div>'
        '<div class="fn-gd-sol"><div class="fn-gd-nr">2</div><h4>Check your scoring</h4>'
        '<p>Every number here – FP/G, projections, best adds – uses <b>your</b> scoring. A points league on ESPN brings it along; otherwise '
        'press <b>Scoring</b> on any page and type the points your league gives.</p>'
        f'<p>Default (ESPN standard): goal {p["g"]:g}, assist {p["a"]:g}, PPP {p["ppp"]:g}, SHP {p["shp"]:g}, shot {p["sog"]:g}, '
        f'hit {p["hit"]:g}, block {p["blk"]:g}. Goalies: win {g["w"]:g}, goal against {g["ga"]:g}, save {g["sv"]:g}, '
        f'shutout {g["so"]:g}, OT loss {g["otl"]:g}.</p>'
        '<p><b>Category leagues</b> (H2H categories / roto): an ESPN category league is recognised by itself; for a roster entered by hand '
        'open <b>Scoring → League type → Categories</b> and pick your league\'s categories. Players are then valued by <b>Value/G</b> – each '
        'category per game compared with an average rostered player (1.0 = average, max 3), added up – and My team shows your chance to win every category.</p>'
        '<p>In Team settings you can also choose what drives projections. The default, <b>Best estimate</b>, mixes the season with a little recent form '
        'and last season, corrected for small samples and shooting luck – on past seasons it was clearly closer to what players did next than the '
        'last 30 or 14 days alone.</p>'
        '<p>With the Pro plan your team and settings are <b>saved to your account</b> (☁ Synced) – the same on every phone and computer.</p></div>'
        '<div class="fn-gd-sol"><div class="fn-gd-nr">3</div><h4>Use it every day</h4><ul>'
        '<li><b>Morning – Overview:</b> the <b>Action feed</b> tells you what to fix: players who play but sit on your ESPN bench, injured '
        'players in your lineup, goalies who will not start, open slots and the best free agent to fill them.</li>'
        '<li><b>My team:</b> who fits your lineup each day. <b>TRY</b> any add or <b>DROP</b> any player to see how your week changes – '
        'nothing changes in your league.</li>'
        '<li><b>Before the waiver deadline:</b> Waiver wire (sort by "Ice time rising" to beat others to a bigger role) and Streamers.</li>'
        '<li><b>Evening:</b> Starting goalies (top of Pickups → Goalie streams) – every game\'s starters with ✓ Confirmed / '
        'Likely, updated every 30 minutes before games – plus the Action feed for your own goalies.</li></ul>'
        '<p><b>Several leagues (Pro):</b> open <b>My team → Team settings → Add another league</b> and set up the next one the same way – an ESPN '
        'league or a roster entered by hand (give it a name, e.g. <i>Yahoo – Friends</i>). A <b>League</b> switch then appears at the top of every '
        'Fantasy page; each league keeps its own roster, lineup slots, scoring and opponent. In <b>Team settings</b> you can also change its name '
        'and colour (<b>Edit</b>) or remove it (nothing changes in ESPN).</p></div>'
        '</div>', unsafe_allow_html=True)
    lp = fan_lapa_pec_url("my-team")
    if lp is not None:
        with st.container(key="fn_saite_gd_start"):
            st.page_link(lp, label="Go to My team and set up ›")
    st.markdown('<div style="height:14px"></div>', unsafe_allow_html=True)

    # ---- 2. kura lapa kam
    lapas = [
        ("Overview", "Fantasy overview", "fantasy", "Tonight at a glance: games, next puck drop, confirmed goalies. A card for each of your leagues "
         "with the projected score and win chance, then the Action feed – what to do now, before puck drop and this week, with TRY where you can test it.",
         "Daily, first stop."),
        ("My team", "Roster optimizer", "my-team", "Puts your best players into the lineup day by day (a C/LW player takes the slot that "
         "leaves room for others). Shows usable starts, games stuck on the bench, open slots, the best adds for those slots and swap ideas. "
         "Weekly matchup: projected final score against this week's opponent, your win chance, games left, open slots and goalie starts, "
         "plus a day-by-day table with the running lead and the best adds for days with open slots. With an ESPN league the opponent and "
         "points so far load by themselves; with a roster entered by hand tap Set opponent and add his players (without the points so far we estimate them from box scores). "
         "Try changes: add or drop players and compare projected points before → after – the matchup updates too.", "Daily and before adding anyone."),
        ("My team", "Fantasy card", "fantasy-card", "Every player, goalies too: the last 14 days against the season, his last 10 games, this week's opponents "
         "and signals. It opens on the player heating up on your team; the list beside it has your team, the hottest players, who is being picked up "
         "(Rising) and the best free agents. Search any player – a team name shows its roster. Tap a player's name in any table to open the same card.",
         "When you are unsure about one player."),
        ("Pickups", "Waiver wire", "waivers", "The best free agents with your scoring. With an ESPN league – only players not taken in your "
         "league; otherwise players rostered in few ESPN leagues (≤ 40% by default). ΔTOI and the \"Only rising ice time\" filter find "
         "players whose role just grew.", "Long-term adds."),
        ("Pickups", "Streamers", "streamers", "Free agents whose teams play the most games and the softest opponents this week – pick up for a few "
         "days, then drop. Opponent chips show B2B and games our model expects to be high-scoring.", "Start of the week and before light nights."),
        ("Pickups", "Goalie streams", "goalie-streams", "On top – Starting goalies: every game tonight with both teams' starters, "
         "✓ Confirmed / Likely / Projected, the time it was confirmed and whether the goalie is yours or a free agent. Below – goalies on "
         "waivers with the most projected starts (a confirmed start counts as a sure one) and easy opponents.", "Evening before games."),
        ("Trade", "Buy low · Sell high", "trade-targets", "Rostered players scoring far below (buy) or above (sell) what their chances are worth "
         "(G − xG, shooting %, PDO).", "When planning a trade."),
        ("Trade", "Trade analyzer", "trade-analyzer", "Your roster is on the left, the other teams' players on the right. Before you pick anyone, the middle shows "
         "ready-made trades that improve your lineup and that the other team should like. Tap a player you want (or one you would give) to see offers just for him, "
         "or tap players on both sides yourself: you see at once who wins, what it does to your next weeks and – in a category league – to every category and "
         "your place in it.", "Before you accept or send a trade."),
        ("Schedule", "Weekly schedule", "weekly-schedule", "Every team's games this week and the next two as a calendar: how busy each night is, how many of "
         "your players play, light nights, easy and tough opponents, back-to-backs. Tap a day – or several – to see only the teams that play then; tap a game for details.",
         "Planning streamers and goalie starts."),
    ]
    h = "".join(f'<div class="fn-gd-l"><div class="g">{e(gr)}</div><div class="n">{e(n)}</div><div class="a">{e(a)}</div>'
                f'<div class="k">{e(k)}</div></div>' for gr, n, _u, a, k in lapas)
    fan_bloks("gd_lapas", "Which page is for what", None, "", f'<div class="fn-gd-lapas" style="margin-top:8px">{h}</div>')
    st.markdown('<div style="height:14px"></div>', unsafe_allow_html=True)

    # ---- 3. galvenie jēdzieni
    jed = [
        ("Fantasy points", "Each stat is worth points in your league (Scoring). FP/G – points per game – is the main number on every page: "
         "it lets you compare a defenseman who blocks shots with a forward who scores."),
        ("Light night", f"A day with ≤ {FAN_VIEGLA_NAKTS} NHL games. Most fantasy teams then have empty lineup slots, so a player who plays "
         "that night almost always counts. Marked with ● or a green ring by the day and a green underline under the game."),
        ("Open slot", "A lineup spot with nobody playing that day – lost points. My team counts them and suggests who fills them."),
        ("Bench game", "Your player plays, but all his slots are already taken by better players – his points do not count."),
        ("Streaming", "Adding a free agent for a few days because his team plays a lot (or on light nights), then dropping him for the next one."),
        ("Buy low / sell high", "Goals follow chances over time. A player with far fewer goals than his xG (G − xG below zero) is likely to heat up – "
         "buy him cheap. Far more goals than xG – likely to cool off – sell while his value is high."),
        ("Rest of season (ROS)", "Value from today to the end of the season: recent form mixed with the season, corrected for luck, × games left."),
        ("Back-to-back (B2B)", "A team's second game on consecutive days. Skaters are more tired and the backup goalie very often starts – "
         "a good spot for skaters facing that team, a risky one for its goalie."),
        ("Small sample", "With few games one good week can make a player look great. Players with under 15 games get an \"8 GP\" style tag, "
         "suggestions need 10+ games (fewer in the first weeks), and the projected FP/G starts from his last season and the average for his position, "
         "not from a handful of games."),
        ("Projected FP/G", "What we expect per game from now on – not what he did last week. Hot and cold streaks mostly fade: the last 14 days alone "
         "predicted the next week about a third worse than this estimate. Goalies are pulled strongly toward the league average, because single starts are very random."),
        ("Win chance", "How often you would win this matchup if the rest of the week were played many times, with normal game-to-game swings. "
         "We tested it on two seasons: when it says 70%, about 7 of 10 such matchups are won."),
        ("Ice time rising", "More minutes usually come before more points – a promotion to the top line or power play after an injury or a "
         "line change. ΔTOI shows the last 5 games against his season average."),
        ("Try changes", "On My team you can add or drop players only on the page and see the new usable starts, open slots and projected "
         "points. Nothing changes in your ESPN league; with a hand-entered roster you can press Keep to save it."),
        ("Hide a task", "The × next to a task in the Action feed hides it: urgent ones and tonight's until tomorrow, the rest until next week. You can undo it "
         "right away or open the hidden ones at the bottom of the feed. It comes back earlier if another player is involved or it gets more serious. "
         "Nothing changes in your league."),
        ("Live score", f"While NHL games are on, the score, projection and win chance of your ESPN league update by themselves {fan_live_biezi()} – a red dot marks it. "
         "When one of your players scores or gets an assist, or your goalie wins, the corners of that league's card flash red and show who it was. "
         "If you open the page after the games, it flashes once for what your team gained overnight. You can switch it off with the gear icon (Goal light)."),
        ("Adds left", "How many players you can still add in this matchup. ESPN counts the limit for the whole matchup: with 1 add per day you get as many "
         "adds as there are days with NHL games, and you may use them all on one day. After the first game of the day starts, a player you add "
         "counts from the next day."),
        ("Best moves", "The best adds for your roster. In a category league they are sorted by how much they raise your win chance this week, with "
         "the categories that change the most. If an injured player can go to a free IR slot, no drop is needed. Players rostered in 80% or more "
         "of ESPN leagues are never suggested as drops."),
        ("Adds and goalie minimum", "ESPN leagues: the add limit and the minimum goalie starts are read from your league. Other leagues: enter them "
         "in Team settings. My team warns you when the goalie minimum is at risk."),
        ("Waivers", "A free agent with a WAIVERS tag cannot play tonight – you put in a claim and, if you get him, he joins your team on that day."),
    ]
    h = '<dl class="fn-gd-v" style="margin-top:8px">' + "".join(f"<dt>{e(a)}</dt><dd>{e(b)}</dd>" for a, b in jed) + "</dl>"
    fan_bloks("gd_jed", "Key ideas", None, "", h)
    st.markdown('<div style="height:14px"></div>', unsafe_allow_html=True)

    # ---- 4. krāsas un čipi (tie paši elementi, kas tabulās)
    kr = [
        ('<span class="fn-op z">BOS</span>', "Easy opponent – allows many goals (for goalies: scores few)."),
        ('<span class="fn-op s">BOS</span>', "Tough opponent – allows few goals (for goalies: scores many). No colour – average."),
        ('<span class="fn-op">@BOS</span>', "@ – away game; without @ – home game."),
        ('<span class="fn-op vg">BOS</span>', "Green underline, green ring or ● – light night (≤ 7 NHL games that day)."),
        ('<span class="fn-op">BOS<sup>B2B</sup></span>', "Back-to-back – the team also played the day before."),
        ('<span class="fn-op hx">BOS</span>', "Gold outline – our model expects 3.4+ goals for this team (shown once the game's prediction is out, "
         "usually the day before). Tap or hover any game chip for its details."),
        ('<span class="fn-op apst">BOS ✓</span>', "Goalie streams: this goalie is the confirmed starter in that game."),
        ('<span class="fn-op cits">BOS</span>', "Goalie streams: another goalie is confirmed for that game – he will not start."),
        ('<span class="fn-sgs ok">✓ Confirmed</span> <span class="fn-sgs lk">Likely</span> <span class="fn-sgs pr">Projected</span>',
         "Starting goalies: announced / expected but not confirmed / no report yet – our estimate from recent starts, rest, back-to-backs and injuries."),
        ('<span class="fn-ro st">BOS</span>', "My team: he starts – fits an open lineup slot that day."),
        ('<span class="fn-ro ok">BOS ✓</span> <span class="fn-ro lk">BOS ?</span>', "My team: your goalie is the confirmed starter / likely but not confirmed."),
        ('<span class="fn-fo h">▲ HOT</span> <span class="fn-fo c">▼ COLD</span> <span class="fn-fo">TOI +2:10</span>', "My team: last 14 days against his season "
         "(FP/G up or down by half), or ice time changed by 2+ minutes per game."),
        ('<i class="fn-lv" style="margin:0 4px"></i>', "Next to a score: live – it updates by itself while games are on."),
        ('<span class="fn-ro bn">BOS</span>', "My team: he plays but sits on the bench – no open slot."),
        ('<span class="fn-ro ns">BOS</span>', "My team: goalie not expected to start."),
        ('<span class="fn-ro out">BOS</span>', "My team: injured – will not play."),
        ('<span class="fn-pl o">3</span>', "My team, row Open slots: empty lineup spots that day."),
        ('<span class="fn-pl cy">4</span> <span class="fn-pl s">2</span>', "Schedule, GP: 4+ games this week (good) / 2 or fewer (bad)."),
        (fan_statuss_html("DAY_TO_DAY") + fan_statuss_html("INJURY_RESERVE"), "Injury status – tap or hover it for the explanation (IR, OUT, DTD, SUSP)."),
        ('<span class="fn-gpz">8 GP</span>', "Small sample – fewer than 15 games this season."),
        ('<span class="fn-try" style="pointer-events:none">TRY</span> <span class="fn-drop" style="opacity:1;position:static">DROP</span>',
         "My team: try adding / dropping a player – only on this page."),
        ('<span class="fn-sz s">☁ Synced</span>', "Your team and settings are saved to your account (Pro) – the same on every device."),
    ]
    h = '<dl class="fn-gd-v" style="margin-top:8px">' + "".join(f"<dt>{a}</dt><dd>{e(b)}</dd>" for a, b in kr) + "</dl>"
    fan_bloks("gd_kr", "Colours and badges", None, "", h)
    st.markdown('<div style="height:14px"></div>', unsafe_allow_html=True)

    # ---- 5. saīsinājumi
    h = '<div class="fn-gd-gl">'
    for gr, rr in FAN_GD_SAISIN:
        h += f'<div class="fn-gd-gr">{e(gr)}</div>' + "".join(f"<div><b>{e(a)}</b><span>{e(b)}</span></div>" for a, b in rr)
    h += "</div>"
    fan_bloks("gd_sais", "Abbreviations", None, "", h)
    st.markdown('<div class="fn-gd-pad">Tip: every table column header and every opponent chip explains itself – hover it with the mouse, '
                'or tap it on a phone (the explanation appears at the bottom of the screen).</div>', unsafe_allow_html=True)
    st.markdown('<div style="height:14px"></div>', unsafe_allow_html=True)

    # ---- 6. BUJ
    buj = [
        ("My ESPN league does not load", "Check the League ID (only the number) and that the league is public: League → Settings → "
         "Basic settings → \"Make league viewable to public\". Private leagues need a login, which this site does not ask for – enter your "
         "roster by hand instead."),
        ("I play on Yahoo, Sleeper or Fantrax", "Use Enter roster by hand – search by name or team, or paste your team page (Paste from your league page) – and set your "
         "scoring with the Scoring button (points or categories). Your opponent can be pasted the same way. Free agents are then "
         "judged by ESPN rostered % (≤ 40% by default) instead of your own league."),
        ("When does the data update?", "Stats and ESPN rostered % – every morning; starting goalies – every 30 minutes before games "
         "(refresh the page to see the latest). "
         "Stats run through yesterday's games."),
        ("My team is gone", "With Pro (☁ Synced in Team settings) your team is saved to your account – sign in with the same password. "
         "Without it, settings live in your browser: a different browser or phone, private mode or clearing site data starts from zero – "
         "set up the team again (with ESPN it takes 10 seconds)."),
        ("My league counts categories, not points", "An ESPN category league is recognised by itself; for a roster entered by hand choose Scoring → "
         "Categories. Players are then valued by your categories (Value/G) and My team shows your chance in each category."),
        ("Why does a player have a small \"8 GP\" tag?", "He has fewer than 15 games this season – his numbers can swing a lot. His projected FP/G "
         "leans on last season and the average for his position until he has played more."),
        ("ESPN is not answering", "It happens for a minute or two. Your league and settings stay safe: the page shows the last copy of your league "
         "or a Try again button."),
        ("Tables move sideways by themselves", "On phones a table nudges once to show there are more columns. You can turn it off in "
         "Settings (gear button at the top)."),
    ]
    h = '<dl class="fn-gd-v" style="margin-top:8px">' + "".join(f"<dt>{e(a)}</dt><dd>{e(b)}</dd>" for a, b in buj) + "</dl>"
    fan_bloks("gd_buj", "Questions", None, "", h)
