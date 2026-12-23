# NHL stats – lapas/fantasy/celvedis.py: Fantasy guide /fantasy-guide (kopš v1.1.170; agrāk How to start /getting-started) un "?" tūre katrā Fantasy lapā.
# Viens saturs divās vietās: FAN_GD_DALAS (lapas daļas: nosaukums, īss teksts, kur tā ir lapā) rāda gan pamācība (vienkāršota lapas bilde ar numuriem),
# gan tūre pašā lapā ("?" pie virsraksta; zīmē skripts kodols/navigacija.py – ture). Mainot lapu, pārbaudi arī šeit: selektori ir FAN_GD_DALAS 3. laukā.
# Pamācībā katrai lapai: bilde ar numuriem, kustīgas darbības (FAN_GD_JS: AIN), zīmes (FAN_GD_ZIMES), "Step by step" (FAN_GD_SOLI) un jautājumi (FAN_GD_BUJ).
# Teksti – angliski, īsi un vienkārši. Saīsinājumu skaidrojumi ņemti no FAN_KOL_PASK / FAN_STATUSA_PASK (fantasy_kopigie.py) – tabulās un šeit tie paši.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

# (atslēga, nosaukums, vienā rindā – kam lapa domāta, lapas adrese vai None)
FAN_GD_SAD = [
    ("st", "Start here", "Connect your league", "my-team"),
    ("ov", "Overview", "What to do tonight and this week", "fantasy"),
    ("mt", "My team", "Your matchup, tasks and lineup", "my-team"),
    ("pk", "Pickups", "Who to add and who to drop", "pickups"),
    ("tr", "Trade analyzer", "Is this trade good for you?", "trade-analyzer"),
    ("bs", "Buy low · Sell high", "Who to trade away and who to get", "trade-targets"),
    ("sc", "Schedule", "Who plays when", "weekly-schedule"),
    ("fc", "Fantasy card", "Any player at a glance", "fantasy-card"),
    ("zi", "Symbols", "What every sign means", None),
    ("va", "Words", "Short meanings of every word and letter", None),
    ("qu", "Questions", "Short answers", None),
]

# lapas daļas: (nosaukums, teksts, kur lapā[, ko tabulā pabīdīt redzamu telefonā]). Kārtība = numuri bildē (FAN_GD_JS: bilde) un tūres soļi.
# Kur lapā – CSS selektors: visi atrastie vienā rāmī; "a || b" – pirmais, kas ir redzams; "a && b" – abi vienā rāmī; "^a" – tikai pirmais tāds elements.
FAN_GD_DALAS = {
    "st": [
        ("ESPN or by hand", "ESPN leagues load by themselves. For any other site enter your players by hand.", ".st-key-pgr_fan_iest_avots button"),
        ("Your league", "Paste the address of your ESPN league.", ".st-key-fan_liga_id, .st-key-fan_man_sar"),
        ("Connect", "Roster, scoring and opponent load by themselves.", ".st-key-fan_liga_btn"),
        ("Your team", "Tap which team is yours. That is all.", ".st-key-fan_liga_kom"),
    ],
    "ov": [
        ("Tonight", "Games tonight and this week. A green day is a light night.", ".fn-band"),
        ("Your leagues", "Projected result and win chance. Tap a card to open that team.", ".fn-gr"),
        ("Last night", "How your team did. Tap it to see every player.", ".fn-gr .ln-a"),
        ("Now", "These cost you points tonight. Do them first.", ".fn-tl .fn-afg-now"),
        ("Before puck", "Do these before the first game. The clock shows the time left.", ".fn-tl .fn-afg-puck"),
        ("This week", "Moves that help you until Sunday.", ".fn-tl .fn-afg-week"),
        ("Open › and ×", "Open the move, or hide the task.", "^.fn-tl a.fn-td-go && ^.fn-tl a.fn-ah"),
    ],
    "mt": [
        ("Your league", "Tap it to switch to another league.", ".st-key-fn_mt_hd .st-key-fn_lsw"),
        ("This week or Next week", "Matchup and lineup for that week.", ".st-key-pgr_fan_k_ned"),
        ("Three buttons", "Refresh from ESPN, scoring and team settings.", ".st-key-fan_liga_atj, .st-key-fn_mt_tb .st-key-fn_popi, .st-key-fan_iest_mainit"),
        ("Matchup", "The projected final result, win chance and empty spots.", ".fn-mc2 .fn-sb, .fn-mc2 .fn-mc-ch"),
        ("Day by day", "Your points against theirs. In category leagues – every category.", ".fn-mc2 .fn-rc-sc, .fn-mc2 .fn-tug"),
        ("Action feed", "What to do in this league.", ".fn-nowstrip .fn-tl || .fn-side-af"),
        ("Roster", "Each box is a game. Blue – he plays for you, orange – he stays on the bench.", ".st-key-fn_ros .fn-tw", "^.st-key-fn_ros .fn-tw .fn-ro"),
        ("Open slots", "Days when a lineup spot is empty.", ".st-key-fn_ros tr.fn-br", "^.st-key-fn_ros tr.fn-br .fn-pl"),
    ],
    "pk": [
        ("When", "Tonight, this week, next week or the rest of the season.", ".bp-v .bp-seg[data-k=skad]"),
        ("Best moves together", "The best set for all the adds you have left.", ".bp-j"),
        ("Free agents", "Best for your team first. Green – fills an empty spot.", ".bp-l .bp-r"),
        ("For you", "What he adds to your week.", ".bp-l .bp-r .bp-ie"),
        ("Who goes", "The player you drop for him. You can choose another.", ".bp-ks"),
        ("Try in my lineup", "See your week with him. Nothing changes in ESPN.", "a.bp-cta"),
    ],
    "tr": [
        ("Trade with", "Pick one team, or leave All teams.", ".mn-pr"),
        ("You give", "Tap your players.", ".mn-l.at"),
        ("You get", "Tap theirs. The number is his value for the rest of the season.", ".mn-l.sa"),
        ("The answer", "Ready offers first. After you pick – who wins and what changes for you.", ".mn-p"),
    ],
    "bs": [
        ("Sell high", "They score more than their chances. Trade them now.", ".bs-g > .bs-k:nth-of-type(1)"),
        ("Buy low", "Unlucky players. The goals should come.", ".bs-g > .bs-k:nth-of-type(2)"),
        ("The bar", "His goals against the goals his chances are worth.", "^.bs-g .bs-vj"),
        ("Find offers", "Opens Trade analyzer with him already picked.", "^.bs-g a.bs-p"),
    ],
    "sc": [
        ("Which week", "This week, next week or in 2 weeks.", ".st-key-pgr_fan_gr_ned"),
        ("Days", "How many NHL games. Tap a day to see only the teams that play then.", ".fn-kal thead .kd-i"),
        ("Games", "Each box is a game. Green – easy opponent, red – tough.", ".fn-kal tbody tr:nth-child(1)"),
        ("Your players", "How many of your players are on that team.", "^.fn-kal .fn-mk"),
        ("Skaters or goalies", "Changes the colours: easy for a skater is hard for a goalie.", ".st-key-pgr_fan_gr_kr"),
        ("GP, Light, Left", "Games this week, on light nights, and still to play.", ".fn-kal thead th.kd-s"),
    ],
    "fc": [
        ("Search", "Any player or a whole team.", ".fc-mk"),
        ("The number", "Fantasy points per game, last 14 days against his season.", ".fc-h .fc-n"),
        ("Last 10 games", "Above the dashed line – better than his average.", ".fc-h .fc-bs"),
        ("This week", "His games. Green – easy opponent, red – tough.", ".fc-h .fc-ned"),
        ("Lists", "Your team, hot players, rising players and free agents.", ".st-key-fc_la .fc-sr"),
    ],
}

# tūre, kamēr komandas vēl nav (lapas tad rāda ko citu); pārējām lapām – FAN_GD_DALAS
FAN_GD_BEZ = {
    "ov": [
        ("Make it yours", "Start here: add your ESPN league or your players.", ".st-key-fn_bl_tuks"),
        ("Tonight", "Games, light nights and the best free player.", ".fn-ov-sg .fn-g4"),
        ("Starting goalies", "Who is confirmed for tonight.", ".fn-ov-sg .fn-sgo"),
        ("This week", "NHL games by day. Green – a light night.", ".st-key-fn_bl_ned"),
        ("Ideas", "Players to add, goalies and trade targets.", ".st-key-fn_bl_pick, .st-key-fn_bl_str, .st-key-fn_bl_vs, .st-key-fn_bl_tr"),
    ],
    "mt": FAN_GD_DALAS["st"],
    "pk": [
        FAN_GD_DALAS["pk"][0],
        ("Free agents", "Best projection first. Green – an easy opponent.", ".bp-l .bp-r"),
        ("Projected", "The points he should score in that time.", ".bp-l .bp-r .bp-ie"),
        ("Add my team", "Then you see who fits your lineup and who to drop.", "a.bp-cta"),
    ],
    "tr": [
        ("You give", "Tap one or more players.", ".mn-l.at"),
        ("You get", "Tap one or more players. The number is his value for the rest of the season.", ".mn-l.sa"),
        ("The answer", "Who wins the trade.", ".mn-p"),
    ],
}
# bezmaksas plānā sava komanda nav pieejama – šie soļi ar citu tekstu: (sadaļa, soļa numurs no 0)
FAN_GD_FREE = {
    ("ov", 0): ("Make it yours", "With Pro you add your own league. Then this page tells you what to do.", ".st-key-fn_bl_tuks"),
    ("pk", 3): ("Your own team", "With Pro you add your team and see who fits and who to drop.", "a.bp-cta"),
}
# tūre telefonā, ja lapa tur izskatās citādi: daļas numurs (no 0) vai cits solis; "pk0", "tr0" – kamēr komandas nav
FAN_GD_TEL = {
    "mt": [0, 1, 2, 5, 3, 4, 6, 7],
    "pk": [0, 1, 2, 3, ("Tap a player", "You see who goes for him and the Try in my lineup button.", "^.bp-l .bp-r"), 4, 5],
    "tr": [0, ("Two lists", "You give – your players. You get – theirs. Tap to switch.", ".mn-tb"), 1, 3],
    "sc": [0, 4, 1, 2, 3, ("GP", "Games this week.", ".fn-kal thead th.kd-s")],
    "pk0": [0, 1, 2, ("Tap a player", "You see his numbers, day by day.", "^.bp-l .bp-r"), 3],
    "tr0": [("Two lists", "Tap to switch between the two sides of the trade.", ".mn-tb"), 0, 2],
}

# detalizētā pamācība: (starpvirsraksts | None, [(īsi, sīkāk)])
FAN_GD_SOLI = {
    "st": [
        ("ESPN league", [
            ("Make the league public.", "In ESPN: League → Settings → Basic settings → “Make league viewable to public” → Yes. Only the league manager can do it."),
            ("Copy the address.", "Open your league in the browser and copy the whole address. The number after leagueId= is enough too."),
            ("Paste it.", "My team → ESPN league → paste → Connect."),
            ("Tap your team.", "Roster, lineup spots, scoring, opponent and taken players load by themselves. Category leagues are recognised too."),
        ]),
        ("Yahoo, Fantrax, Sleeper or a private league", [
            ("Choose Enter roster by hand.", "Type a name and tap the player. Type a team, for example rangers, to see its whole roster."),
            ("Or paste the whole page.", "Open your team on Yahoo or Fantrax, press Ctrl+A and Ctrl+C, then use Paste from your league page. We find the players in the text."),
            ("Set the lineup spots.", "How many C, LW, RW, F, D, UTIL, G and bench spots your league has."),
            ("Check the scoring.", "Press Scoring and type the points your league gives, or pick Categories. Every number on the site uses it."),
            ("Set your opponent.", "My team → Set opponent. Then you see the matchup and your win chance."),
            ("Keep it fresh.", "After adds, drops or trades paste the page again. We remind you after 3 days."),
        ]),
        ("Every day", [
            ("Morning: Overview.", "Do the tasks under Now."),
            ("Before the games: Overview again.", "Goalie news keeps coming until the first game."),
            ("Before the weekend: Pickups and Schedule.", "Next week shows who to add for the next matchup."),
        ]),
        ("More than one league", [
            ("Add another league.", "My team → gear → Add another league (Pro). Then you switch leagues at the top of every page."),
            ("Change its name or colour.", "My team → gear → Edit. Only here, nothing changes in ESPN."),
        ]),
    ],
    "ov": [(None, [
        ("Start with Now.", "A player on your bench, an injured player in the lineup, too few goalie starts – these cost you points tonight."),
        ("Press the button on the right.", "Open › shows the move with everything already picked. Fix lineup › opens My team."),
        ("Make the change in ESPN.", "This site never changes your league. When you are done, press Refresh in My team or wait 2 minutes – the task disappears."),
        ("Then Before puck.", "The clock shows how long until the first game. Goalie news is checked every 30 minutes."),
        ("Then This week.", "“Best move after that” means: after you have done the first one."),
        ("Not interested?", "× hides the task. Tonight’s tasks come back tomorrow, the others next week. Undo and Show bring them back at once."),
        ("Look at your leagues.", "The big numbers are the projected final result. “Now” is the result so far. The label in the corner is your win chance."),
        ("Last night.", "In the morning the bottom of each card shows how your team did. Tap it: every player, what stayed on your bench and their best players."),
        ("Tonight at the top.", "Games, first puck, confirmed goalies and how many of your players play. The bars show how many games each day has."),
    ])],
    "mt": [(None, [
        ("Pick the league.", "Tap the league card at the top. The menu shows all your leagues."),
        ("This week or Next week.", "Next week helps you plan: matchup, empty spots and lineup."),
        ("Read the matchup.", "The big numbers are the projected final result: what you have now plus what your players should still add. Win chance is just below."),
        ("Points league: the line.", "Above the middle you are ahead, below you are behind. Under each day: your projected points against theirs."),
        ("Category league: the bars.", "One row for each category. Green to the right – you should win it. Red to the left – they should. Chance shows how likely you win it."),
        ("Read the roster.", "Each box is a game. Blue – he plays for you. Orange – he stays on the bench, because better players take the spots. A highlighted row – he plays tonight but sits on your ESPN bench."),
        ("Look at Open slots.", "The last row shows days when a lineup spot is empty. A player you add for that day counts at once."),
        ("The three buttons.", "Refresh loads your team from ESPN. Scoring shows the points or categories. The gear opens Team settings."),
        ("Team settings.", "Add or remove a league, change its name and colour, pick your team, lineup spots and what the projections use."),
        ("When you are trying a move.", "A bar on top shows the move and what it changes. × brings your real team back. Nothing changes in ESPN."),
    ])],
    "pk": [(None, [
        ("Pick when.", "Tonight – who helps in today’s games. This week – until Sunday. Next week – for planning. Rest of season – players to keep."),
        ("Pick a position.", "All, F, D or Goalies. The magnifier finds any free agent by name or team."),
        ("Read the row.", "Each box is a game. Green fills an empty spot in your lineup. Blue plays instead of a weaker player. Grey would sit on your bench. The number on the right is what he adds to your week."),
        ("Tap the player.", "You see each day, who should go, and in a category league what changes in every category."),
        ("Look at Who goes.", "We suggest up to three players. Choose another shows your whole team. Nobody means you have an empty roster spot."),
        ("Press Try in my lineup.", "My team opens with this move. Go back to Pickups to add one more on top."),
        ("Or take the whole set.", "Best moves together finds the best moves for all the adds you have left. Try all shows them in your week."),
        ("Goalies.", "The percent is his chance to start that day. ✓ means the team confirmed him. All games shows tonight’s starters in every game."),
        ("Sort.", "Best for you, Most added, Last 14 days, More ice time – or a category you need."),
        ("Make the move in ESPN.", "Then press Refresh in My team."),
    ])],
    "tr": [(None, [
        ("Start with the offers.", "Before you pick anybody, the middle shows ready trades. They make your team better, and the other team should like them too."),
        ("Choose the kind.", "Likely yes – they gain 5% or more. Best for you – you gain the most, they lose nothing. 1-for-1 – one player for one player."),
        ("Players you keep.", "Under the offers. Pick players you never want to trade – they will not be offered."),
        ("Pick one player.", "Tap a player you want, or one you would give. The middle shows offers just for him."),
        ("Or build it yourself.", "Tap players on both sides, up to 5 each."),
        ("Read the two dots.", "Right of the middle – that team gains. Left – it loses. “Both teams win” is a trade they should accept."),
        ("Your lineup, week by week.", "Your points before and after the trade, and your place in the league. In a category league you see every category."),
        ("When the sides are not equal.", "You get fewer players – the best free agent takes the free spot. You get more – your weakest player goes. The text says who."),
        ("Copy offer.", "Copies the trade as text. Send it to the other manager."),
    ])],
    "bs": [(None, [
        ("What “expected” means.", "Every shot has a chance to be a goal. Added up, they tell how many goals a player should have by now."),
        ("Sell high.", "He has many more goals than expected. It will slow down – trade him while everybody wants him."),
        ("Buy low.", "He has fewer goals than expected. They should come, and right now he is cheaper."),
        ("Free in your league.", "Unlucky players nobody has. Add opens him in Pickups."),
        ("Find offers.", "Opens Trade analyzer with this player already picked."),
        ("Season or Last 30 days.", "Last 30 days shows who is lucky or unlucky right now."),
    ])],
    "sc": [(None, [
        ("Pick the week.", "This week, next week or in 2 weeks."),
        ("Look at the days.", "The number is how many NHL games are played. The ring is full when all 32 teams play. Green – a light night."),
        ("Why light nights matter.", "On busy nights your lineup is full and extra players sit on the bench. On a light night almost everybody you have counts."),
        ("Tap a day.", "Teams that play that day stay, the other days go grey. Tap more days to find the teams with the most games on them – the corner says how many. Show all brings everybody back."),
        ("Read the boxes.", "Green – an easy opponent, red – a tough one. @ – an away game. A gold frame – our model expects 3.4 or more goals for this team."),
        ("Skaters or goalies.", "A weak defense is good for your skaters. A weak attack is good for your goalies."),
        ("On the right.", "GP – games this week. Light – how many of them on light nights. Left – games still to play."),
        ("The star.", "★ shows how many of your players are on that team."),
    ])],
    "fc": [(None, [
        ("Find a player.", "Type a name, or a team to see its whole roster. You can also tap a player’s name on any page."),
        ("The big number.", "Fantasy points per game in the last 14 days. Next to it – how much better or worse than his season."),
        ("Last 10 games.", "One bar – one game. The dashed line is his season average. A red bar – he lost you points that day."),
        ("This week.", "His games, with the same colours as in Schedule."),
        ("Open full card.", "Shows more: goals, assists, shots, hits and ice time – last 14 days against his season."),
        ("Signals.", "What stands out: more ice time, goals that should come, a tired team, an easy week."),
        ("All numbers.", "One table: season, last 30 and last 14 days."),
        ("Lists on the right.", "My team – by form. Hot – best in the last 14 days. Rising – others are adding them. Free agents – the best nobody has."),
        ("Full stats card.", "Opens his page in Statistics."),
    ])],
}

# jautājumi: (tēma, jautājums, atbilde, kurās lapās arī rādīt)
FAN_GD_BUJ = [
    ("Getting started", "Does this site change anything in my league?", "No. It only reads your league. You make every move in ESPN yourself.", "st ov pk"),
    ("Getting started", "My ESPN league does not load", "Check that it is public: League → Settings → Basic settings → Make league viewable to public. Private leagues need a login, and we never ask for it – enter your roster by hand instead.", "st"),
    ("Getting started", "I play on Yahoo, Sleeper or Fantrax", "Choose Enter roster by hand, or paste your team page. Set your scoring once. Free agents are then players that few ESPN teams have, because we cannot see your league.", "st"),
    ("Getting started", "My league counts categories, not points", "ESPN category leagues are recognised by themselves. By hand: Scoring → Categories, then pick yours.", "st"),
    ("Getting started", "Can I have several leagues?", "Yes, with Pro: My team → gear → Add another league. Each one keeps its own roster, scoring and opponent.", "st mt"),
    ("Getting started", "My team is gone", "Without Pro your team is kept in this browser. Another browser, a private window or cleared site data starts from zero. With ESPN it takes ten seconds to add it again.", "st"),
    ("Getting started", "ESPN is not answering", "It happens for a minute or two. Your settings are safe. Press Try again.", "st mt"),
    ("Matchup and numbers", "What is the projected final result?", "The points you have now plus what your players should still add: points per game × their games, with your best lineup every day.", "ov mt"),
    ("Matchup and numbers", "What is win chance?", "How often you would win if the rest of the week were played many times. We tested it on two seasons: when it says 70%, about 7 of 10 such matchups are won.", "ov mt pk"),
    ("Matchup and numbers", "Why do the numbers change during the day?", "Goalie news, injuries, moves in your league and – while games are on – the score.", "ov mt"),
    ("Matchup and numbers", "Where is Last night?", "It comes in the morning, when all results are in, and goes away when the next game starts or after 24 hours.", "ov"),
    ("Matchup and numbers", "What does “left on your bench” mean?", "These players had a game, and your lineup had a free spot for them. Next time move them in before the games.", "ov"),
    ("Matchup and numbers", "What is FP/G?", "Fantasy points per game with your league’s scoring. It lets you compare a defenseman who blocks shots with a forward who scores.", "mt pk fc"),
    ("Matchup and numbers", "What is Value/G?", "The same for category leagues. In every category he is compared with an average rostered player (1.0 = average, 3 = the most), then all categories are added up.", "mt pk"),
    ("Matchup and numbers", "What is Best estimate?", "The season with a little recent form, corrected for luck and few games. In our tests it was closer to what players did next than the last 30 or 14 days alone.", "mt"),
    ("Matchup and numbers", "He is so hot. Why is he not projected higher?", "Hot and cold streaks mostly fade. Two great weeks change the projection only a little.", "fc"),
    ("Matchup and numbers", "Why does my player stay on the bench?", "Better players already take every spot he can play in that day.", "mt"),
    ("Matchup and numbers", "What is a light night?", "A day with 7 or fewer NHL games. Most lineups have empty spots then, so a player who plays that night almost always counts.", "ov sc"),
    ("Matchup and numbers", "I picked three days in Schedule. Why do the teams play only two of them?", "Nobody plays three days in a row. The list keeps the teams with the most games on the days you picked.", "sc"),
    ("Matchup and numbers", "What is an open slot?", "A lineup spot with nobody playing that day. Those are lost points.", "mt pk"),
    ("Adds and waivers", "How many adds do I have left?", "Pickups shows it at the top right. ESPN counts them for the whole matchup, and you may use them all on one day.", "pk"),
    ("Adds and waivers", "The games have started. Can I still add somebody?", "Yes, but he plays from the next game day.", "pk ov"),
    ("Adds and waivers", "What does waivers mean?", "Another team dropped him not long ago. You put in a claim, and if you get him, he joins your team on the day shown.", "pk"),
    ("Adds and waivers", "Why is a star never suggested as a drop?", "Players on 80% or more of ESPN teams are never suggested. You can still pick one under Choose another.", "pk"),
    ("Adds and waivers", "Why does it say that nobody goes?", "You have an empty roster spot, or an injured player can move to a free IR spot.", "pk"),
    ("Adds and waivers", "What is streaming?", "Adding a free agent for a few games because his team plays a lot, then swapping him for the next one.", "pk sc"),
    ("Adds and waivers", "Points or win chance – which one matters?", "In a points league – points. In a category league – win chance: ten more shots do not help if you already win shots.", "pk"),
    ("Goalies", "How do you know who starts?", "From Daily Faceoff, checked every 30 minutes before games. ✓ – the team confirmed him. Without news we estimate from recent starts, rest and injuries.", "pk mt"),
    ("Goalies", "What is the goalie minimum?", "Some leagues want, for example, 3 goalie starts a week. With fewer, GAA and SV% do not count for you. The Action feed warns you in time.", "ov mt"),
    ("Goalies", "My goalie does not start. What now?", "Pickups → Goalies shows free goalies with the best chance to start.", "mt pk"),
    ("Goalies", "What is B2B?", "Back-to-back: the team also played the day before. The second goalie often starts.", "sc mt"),
    ("Trades", "What is the number next to a player?", "His value for the rest of the season: projected points per game × games left.", "tr"),
    ("Trades", "Will they accept it?", "When the other team gains 5% or more, they should say yes.", "tr"),
    ("Trades", "Are injured players counted?", "They are valued as if healthy. Look at the IR or OUT tag before you offer.", "tr"),
    ("Trades", "Why is there a free agent in the trade?", "If you give two players and get one, you have a free roster spot. The best free agent fills it.", "tr"),
    ("Trades", "What are expected goals?", "How many goals his shots are usually worth. Over a season goals come back to this number.", "bs"),
    ("Data", "When does the data update?", "Stats and rostered % – every morning. Goalies – every 30 minutes before games. Your ESPN team – every 2 minutes. The score – __LIVE__ while games are on.", "ov"),
    ("Data", "What is rostered %?", "On how many of 100 ESPN teams the player is.", "pk fc"),
    ("Data", "Which time do you show?", "Riga time. Days follow the NHL: a game at 03:00 on Wednesday belongs to Tuesday.", "ov sc"),
    ("Data", "What is the small “8 GP” tag?", "He has played only 8 games this season. A few games can fool you, so his projection leans on last season.", "fc"),
    ("Your account", "What is free and what is Pro?", "Free: Overview, Schedule, this guide and the top 3 in every list. Pro: your own team, full lists, Trade analyzer and player cards.", ""),
    ("Your account", "How do I change dark and light?", "The gear at the top right → Theme.", ""),
    ("Your account", "Why does my league card flash red?", "One of your players just scored or got an assist, or your goalie won. Switch it off: gear at the top right → Goal light.", "ov"),
    ("Your account", "Tables move by themselves on my phone", "They slide once to show there is more on the right. Switch it off: gear at the top right → Table swipe hint.", ""),
]

# zīmes: (grupa, zīmes HTML, ko nozīmē, kurās lapās rādīt)
FAN_GD_ZIMES = [
    ("Games in your lineup", '<span class="fn-ro st">BOS</span>', "he plays for you", "mt"),
    ("Games in your lineup", '<span class="fn-ro bn">BOS</span>', "he stays on the bench – better players take the spots", "mt"),
    ("Games in your lineup", '<span class="fn-ro out">BOS</span>', "injured, will not play", "mt"),
    ("Games in your lineup", '<span class="fn-pl o">3</span>', "open slots – empty lineup spots that day", "mt"),
    ("Games in your lineup", '<span class="fn-sl bn w">BN</span>', "on your ESPN bench, but he plays tonight", "mt"),
    ("Games in your lineup", '<span class="fn-sl">UTIL</span>', "his spot in your ESPN lineup", "mt"),
    ("Games in your lineup", '<span class="fn-sl ir">IR</span>', "on injured reserve", "mt"),
    ("Games of a free agent", '<i class="gd-cp z">NYI</i>', "fills an empty spot in your lineup", "pk"),
    ("Games of a free agent", '<i class="gd-cp c">NYI</i>', "plays instead of someone weaker", "pk"),
    ("Games of a free agent", '<i class="gd-cp p">NYI</i>', "would sit on your bench", "pk"),
    ("Games of a free agent", '<i class="gd-cp o m">3 open</i>', "empty spots in your lineup that day", "pk"),
    ("Games of a free agent", '<i class="gd-cp o m">waivers · Thu</i>', "you need a claim; he joins on Thursday", "pk"),
    ("Games of a free agent", '<i class="gd-ad"><u></u><u></u><u class="t"></u><u class="n"></u></i>', "adds: left, used by the move you are trying, already used", "pk"),
    ("Games of a free agent", '<i class="gd-cp z m">SOG +8%</i>', "your chance to win that category changes by this much", "pk"),
    ("Goalies", '<i class="gd-cp o">97%</i>', "his chance to start", "pk"),
    ("Goalies", '<i class="gd-cp z">✓</i>', "the team confirmed him", "pk"),
    ("Goalies", '<span class="fn-ro ok">BOS ✓</span>', "your goalie starts, confirmed", "mt"),
    ("Goalies", '<span class="fn-ro lk">BOS ?</span>', "your goalie should start, not confirmed", "mt"),
    ("Goalies", '<span class="fn-ro ns">BOS</span>', "your goalie probably will not start", "mt"),
    ("Goalies", '<span class="fn-sgs ok">✓ Confirmed</span>', "announced", "pk"),
    ("Goalies", '<span class="fn-sgs lk">Likely</span>', "expected, not confirmed", "pk"),
    ("Goalies", '<span class="fn-sgs pr">Projected</span>', "no news yet, our estimate", "pk"),
    ("Schedule", '<span class="fn-op z">BOS</span>', "easy opponent", "sc"),
    ("Schedule", '<span class="fn-op">BOS</span>', "average opponent", "sc"),
    ("Schedule", '<span class="fn-op s">BOS</span>', "tough opponent", "sc"),
    ("Schedule", '<span class="fn-op">@BOS</span>', "away game; without @ – at home", "sc mt"),
    ("Schedule", '<span class="fn-op vg">BOS</span>', "light night – 7 or fewer NHL games", "sc mt"),
    ("Schedule", '<b class="gd-pt">●</b>', "light night, next to a day", "mt"),
    ("Schedule", '<span class="fn-op">BOS<sup>B2B</sup></span>', "second game in two days", "sc mt"),
    ("Schedule", '<span class="fn-op hx">BOS</span>', "our model expects 3.4 or more goals for this team", "sc"),
    ("Schedule", '<span class="fn-mk">★ 4</span>', "four of your players are on this team", "sc"),
    ("Schedule", '<span class="fn-pl cy">4</span>', "4 or more games this week", "sc"),
    ("Schedule", '<span class="fn-pl s">2</span>', "2 or fewer games this week", "sc"),
    ("Next to a player", '<span class="fn-fo h">▲ HOT</span>', "last 14 days much better than his season", "mt"),
    ("Next to a player", '<span class="fn-fo c">▼ COLD</span>', "last 14 days much worse than his season", "mt"),
    ("Next to a player", '<span class="fn-fo">TOI +2:26</span>', "his ice time per game changed by 2 minutes or more", "mt"),
    ("Next to a player", "__DTD__", "minor injury, may play", "mt pk"),
    ("Next to a player", "__OUT__", "injured, will miss the next game", "mt"),
    ("Next to a player", "__IR__", "injured reserve, out for longer", "mt tr"),
    ("Next to a player", "__SUSP__", "suspended", ""),
    ("Next to a player", '<span class="fn-gpz">8 GP</span>', "only 8 games this season – be careful with his numbers", ""),
    ("Next to a player", '<span class="fn-try-z" style="margin:0">TRY</span>', "you are trying him; he is not on your team", "mt"),
    ("Tasks", '<b class="gd-pt r">●</b>', "Now – do it first", "ov"),
    ("Tasks", '<b class="gd-pt y">●</b>', "Before puck – before the first game", "ov"),
    ("Tasks", '<b class="gd-pt c">●</b>', "This week", "ov"),
    ("Tasks", '<i class="gd-cp p t">×</i>', "hide the task", "ov"),
    ("Scores", '<i class="fn-lv" style="margin:0 4px"></i>', "live – the score updates by itself", "ov mt"),
    ("Scores", '<i class="gd-cp c m">Win 76%</i>', "your chance to win the matchup", "ov"),
    ("Scores", '<b class="gd-sk z">+4.9</b>', "what the move adds to your week", "ov pk"),
    ("Scores", '<i class="gd-st"></i>', "the colour of your league; it flashes red when your player scores", "ov"),
    ("Buttons", "~at", "Refresh – load your team from ESPN again", "mt"),
    ("Buttons", "~pu", "Scoring – points or categories of your league", "mt"),
    ("Buttons", "~ie", "Team settings; at the very top of the site – theme and other settings", "mt"),
    ("Buttons", "~me", "find a player", "pk tr"),
    ("Buttons", "~so", "sort the list", "pk"),
    ("Buttons", "~pl", "add him to the trade", "tr"),
    ("Buttons", "~ok", "he is in the trade; tap again to remove him", "tr"),
    ("Buttons", '<i class="gd-qz">?</i>', "a short tour of the page you are on", ""),
]

FAN_GD_SAISIN = [
    ("Lineup spots", [
        ("C", "Center."), ("LW", "Left wing."), ("RW", "Right wing."), ("F", "Forward spot – any C, LW or RW can play here."),
        ("D", "Defenseman."), ("G", "Goalie."), ("UTIL", "Any skater – forward or defenseman."),
        ("BN / BE", "Bench – players there score no points that day."), ("IR", "Injured reserve – an injured player there does not take a roster spot."),
    ]),
    ("Skaters", [
        ("GP", "Games played."), ("G", FAN_KOL_PASK["G"]), ("A", FAN_KOL_PASK["A"]), ("PPP", FAN_KOL_PASK["PPP"]),
        ("SHP", "Points while his team is a man down."), ("SOG", FAN_KOL_PASK["SOG"]),
        ("HIT", FAN_KOL_PASK["HIT"]), ("BLK", FAN_KOL_PASK["BLK"]), ("+/-", "Goals for minus goals against while he is on the ice."),
        ("PIM", "Penalty minutes."), ("FOW", "Faceoffs won."), ("TOI / ATOI", "Ice time per game."),
    ]),
    ("Goalies", [
        ("GS", FAN_KOL_PASK["GS"]), ("W", FAN_KOL_PASK["W"]), ("OTL", "Losses in overtime or a shootout."), ("GA", "Goals against."),
        ("SV", "Saves."), ("SV%", "Share of shots he stopped."), ("GAA", "Goals against per 60 minutes."), ("SO", FAN_KOL_PASK["SO"]),
    ]),
    ("Fantasy", [
        ("FP", "Fantasy points: stats × the points your league gives for them."), ("FP/G", "Fantasy points per game."),
        ("Value/G", "The same for category leagues."), ("Proj", "Projected – what we expect him to add."),
        ("Rostered %", "On how many of 100 ESPN teams he is."), ("Trend", "Change in rostered % over 7 days."),
        ("Open slot", "A lineup spot with nobody playing that day."), ("Light night", "7 or fewer NHL games that day."),
        ("B2B", "Back-to-back – the team also played the day before."), ("Waivers", "Dropped not long ago; you need a claim to get him."),
        ("Stream", "Add a player for a few games, then swap him."), ("Swing", "Categories that can still go either way."),
        ("Matchup", "Your week against one opponent."), ("H2H", "Head-to-head – you play one opponent each week."), ("Roto", "Everybody is ranked in every category all season."),
    ]),
    ("Luck", [
        ("xG", "Expected goals – how many goals his shots are usually worth."), ("ixG/60", "Expected goals from his own shots per 60 minutes."),
        ("Sh%", "Share of his shots that were goals."), ("PDO", "Luck of his team with him on the ice. About 100 is normal."),
    ]),
    ("Injuries", [(k, v) for k, v in FAN_STATUSA_PASK.items()]),
]
FAN_GD_LAPAS = {"fantasy": "ov", "my-team": "mt", "pickups": "pk", "trade-analyzer": "tr", "trade-targets": "bs", "weekly-schedule": "sc", "fantasy-card": "fc"}      # adrese → sadaļa


def fan_ture_html():
    """"?" pie lapas virsraksta: poga ar tūres soļiem (data-tu) – skripts ture() (kodols/navigacija.py) izgaismo īstās vietas lapā. Citās lapās – ""."""
    k = FAN_GD_LAPAS.get(getattr(globals().get("lapas"), "url_path", ""))
    if not k or st.session_state.get("_fan_demo"):                               # demo priekšskatījums (free plāns) ir aizmiglots – tūres nav
        return ""
    if k == "ov":                                                                 # vai kāda līga jau ir pievienota
        bez = all(fan_liga_tuksa(s) for s in fan_ligas()[0])
    else:
        bez = k in FAN_GD_BEZ and fan_liga_tuksa(fan_iest())                      # no iestatījumiem – ESPN ielādi virsraksts negaida
    dalas, tel = (FAN_GD_BEZ[k], FAN_GD_TEL.get(k + "0")) if bez else (FAN_GD_DALAS[k], FAN_GD_TEL.get(k))
    if bez and not ir_funkcija("pro"):
        dalas = [FAN_GD_FREE.get((k, i), x) for i, x in enumerate(dalas)]
    k = "st" if bez and k in ("ov", "mt") else k                                  # beigās – pamācības sadaļa "Start here"
    solis = lambda x: [x[2], x[0], x[1], *x[3:]]                                  # noqa: E731
    dati = {"k": k, "n": next(x[1] for x in FAN_GD_SAD if x[0] == k), "h": iekseja_saite("fantasy-guide", gs=k), "d": [solis(x) for x in dalas]}
    if tel:
        dati["m"] = [solis(dalas[x] if isinstance(x, int) else x) for x in tel]
    return ('<span class="fn-q" role="button" tabindex="0" title="Show me around" aria-label="Show me around" '
            f'data-tu="{_html.escape(json.dumps(dati, ensure_ascii=False, separators=(",", ":")))}">?</span>')


def fan_gd_dati():
    """Pamācības saturs pārlūka daļai (FAN_GD_JS)."""
    zim = {"__DTD__": "DAY_TO_DAY", "__OUT__": "OUT", "__IR__": "INJURY_RESERVE", "__SUSP__": "SUSPENSION"}
    return {
        "s": [[k, n, a, u or "", iekseja_saite(u) if u else ""] for k, n, a, u in FAN_GD_SAD],
        "d": {k: [list(x[:2]) for x in v] for k, v in FAN_GD_DALAS.items()},
        "o": FAN_GD_SOLI, "q": [[t, j, a.replace("__LIVE__", fan_live_biezi()), p.split()] for t, j, a, p in FAN_GD_BUJ],
        "z": [[g, fan_statuss_html(zim[h]) if h in zim else h, t, p.split()] for g, h, t, p in FAN_GD_ZIMES], "v": FAN_GD_SAISIN, "p": 0 if ir_funkcija("pro") else 1,
        **({"iz": st.session_state["_fan_gd_iz"]} if st.session_state.get("_fan_gd_iz") else {}),
    }


def lapa_fan_uz_celvedi():
    """Vecā adrese /getting-started → /fantasy-guide."""
    st.switch_page(lapa_pec_url("fantasy-guide"))


def lapa_fan_celvedis():
    import streamlit.components.v1 as components
    fan_galva("Fantasy guide", "How every page works.", ligas=False)
    gs = nav_mirkla("gs").get("gs", "")                                          # sadaļa, ko atvērt (no tūres beigām vai citas lapas)
    if gs:
        st.session_state["_fan_gd_iz"] = {"n": str(time.time_ns()), "s": gs[:3]}
    elif st.session_state.get("_lapa_iepr") != "fantasy-guide":
        st.session_state.pop("_fan_gd_iz", None)
    st.markdown(FAN_GD_CSS + '<div class="gd-vieta"><div class="gd-ield">Opening the guide…</div></div>', unsafe_allow_html=True)
    v = hashlib.md5(FAN_GD_JS.encode()).hexdigest()[:8]
    js = json.dumps(fan_gd_dati(), ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    components.html(f'<script type="application/json" id="dt">{js}</script><script>(function () {{ var w = window.parent, d = w.document;\n' + FAN_GD_JS.replace("__V__", v)
                    + f"\nif (!w.__nhlGd || w.__nhlGd.v !== '{v}') {{ try {{ var s = d.createElement('script'); s.textContent = '(' + gd.toString() + ')(window, document)'; "
                    "(d.head || d.body).appendChild(s); s.remove(); } catch (e) {} if (!w.__nhlGd) gd(w, d); }\nw.__nhlGd.dati(document.getElementById('dt').textContent); })();</script>", height=0)


FAN_GD_CSS = """<style>
.gd-ield { padding: 26px 20px; border: 1px solid var(--d-b); border-radius: 20px; background: var(--d-galva); color: var(--d-d); font: 600 14px/1.4 Inter, sans-serif; } .gd-vieta.gat > .gd-ield { display: none; }
.gd { --gk: #04073f; --gc: #070c52; --gl: rgba(255,255,255,.11); --gp: rgba(255,255,255,.2); --gz: #6ee7b7; --gc2: #a5f3fc; --go: #fcd34d; --gv: #34d399; --gs: #fb8585; color: var(--d-t); font: 500 15px/1.5 Inter, sans-serif; display: grid; grid-template-columns: 196px minmax(0, 1fr); gap: 30px; align-items: start; }
html.gaiss .gd { --gk: #e9eff9; --gc: #ffffff; --gl: rgba(11,31,74,.13); --gp: rgba(11,31,74,.17); --gz: #047857; --gc2: #0e7490; --go: #92400e; --gv: #059669; --gs: #dc2626; }
.gd, .gd *, .gd *::before, .gd *::after { box-sizing: border-box; } .gd button { font: inherit; color: inherit; background: none; border: 0; padding: 0; margin: 0; cursor: pointer; text-align: left; -webkit-tap-highlight-color: transparent; } .gd :is(h3, h4, p, ol, dl, dd, figure) { margin: 0; padding: 0; } .gd :is(button, input, a):focus-visible { outline: 2px solid var(--d-c); outline-offset: 2px; } .gd i { font-style: normal; }
.gd-ic { width: 18px; height: 18px; flex: none; stroke: currentColor; fill: none; stroke-width: 1.9; stroke-linecap: round; stroke-linejoin: round; }
/* izvēlne un meklētājs */
.gd-m { position: sticky; top: calc(var(--tb-top, 70px) + 10px); display: grid; gap: 3px; } .gd .gd-m > button { display: flex; align-items: center; gap: 11px; min-height: 42px; padding: 0 13px; border-radius: 12px; color: var(--d-m); font-weight: 600; font-size: 14px; line-height: 1.2; } .gd .gd-m > button:hover { background: var(--d-seg-h); color: var(--d-t); } .gd .gd-m > button[aria-pressed="true"] { background: var(--d-seg-akt); box-shadow: inset 0 0 0 1px var(--d-seg-loks); color: var(--d-t); } .gd-m hr { width: 100%; height: 1px; margin: 7px 0; border: 0; background: var(--d-b); }
.gd-me { display: flex; align-items: center; gap: 10px; height: 46px; padding: 0 14px; margin: 0 0 26px; border-radius: 14px; border: 1px solid var(--d-b); background: var(--d-seg); color: var(--d-d); } .gd-me:focus-within { border-color: var(--d-c); } .gd .gd-me input { flex: 1; min-width: 0; height: 100%; border: 0; outline: 0; background: none; color: var(--d-t); font: 600 15px/1 Inter, sans-serif; -webkit-appearance: none; appearance: none; } .gd-me input::placeholder { color: var(--d-d); opacity: 1; font-weight: 500; } .gd .gd-me button { display: grid; place-items: center; width: 30px; height: 30px; border-radius: 9px; }
.gd-s { min-width: 0; } .gd-h { display: flex; align-items: center; gap: 15px; margin: 0 0 20px; } .gd-hi { flex: none; display: grid; place-items: center; width: 48px; height: 48px; border-radius: 15px; background: color-mix(in srgb, var(--d-c) 15%, transparent); color: var(--d-c); } .gd-hi .gd-ic { width: 22px; height: 22px; } .gd .gd-h h3 { font: 700 25px/1.15 'Plus Jakarta Sans', Inter, sans-serif !important; letter-spacing: -.02em; color: var(--d-t); padding: 0; } .gd-h p { color: var(--d-d); font-size: 15px; margin-top: 2px; } .gd-h > div { min-width: 0; margin-right: auto; } .gd-pro { display: inline-grid; place-items: center; height: 23px; margin-left: 11px; padding: 0 9px; border-radius: 8px; border: 1px solid rgba(251,191,36,.4); background: rgba(251,191,36,.15); color: var(--go); font: 800 12px/1 Inter, sans-serif; letter-spacing: .02em; vertical-align: 4px; }
.gd a.nav-a.gd-go, .gd a.nav-a.gd-go:is(:hover, :visited) { flex: none; display: grid; place-items: center; height: 42px; padding: 0 17px; border-radius: 13px; border: 1px solid var(--d-seg-loks) !important; background: color-mix(in srgb, var(--d-c) 9%, transparent); color: var(--d-c) !important; font: 700 14px/1 Inter, sans-serif !important; text-decoration: none !important; white-space: nowrap; } .gd a.nav-a.gd-go:hover { background: color-mix(in srgb, var(--d-c) 18%, transparent); }
/* lapas bilde ar numuriem */
.gd-k { display: grid; grid-template-columns: minmax(0, 1.6fr) minmax(0, 1fr); gap: 26px; align-items: start; } .gd-k > div { min-width: 0; } .gd-kl { display: grid; gap: 3px; align-self: center; } .gd .gd-kl button { display: flex; gap: 13px; align-items: center; width: 100%; padding: 9px 12px; border-radius: 14px; } .gd .gd-kl button:is(:hover, .on) { background: color-mix(in srgb, var(--d-c) 11%, transparent); } .gd-kl b { display: block; font-size: 15px; font-weight: 700; line-height: 1.3; } .gd-kl small { display: block; font-size: 13.5px; line-height: 1.42; color: var(--d-d); }
.gd-nr { flex: none; display: inline-grid; place-items: center; width: 27px; height: 27px; border-radius: 50%; background: var(--d-c); color: #04122b; font: 800 13px/1 Inter, sans-serif; } html.gaiss .gd-nr, html.gaiss .gd .gd-dz { color: #fff; }
.gd-gl { display: block; margin: 34px 0 14px; font: 800 11.5px/1.2 Inter, sans-serif; letter-spacing: .13em; text-transform: uppercase; color: var(--d-d); }
/* zīmes */
.gd-zl { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 292px), 1fr)); gap: 12px 26px; } .gd-z { display: grid; grid-template-columns: 108px minmax(0, 1fr); gap: 14px; align-items: center; font-size: 14px; line-height: 1.4; color: var(--d-m); } .gd-z > span:first-child { display: flex; justify-content: center; align-items: center; min-width: 0; height: 46px; border-radius: 13px; background: var(--d-seg); border: 1px solid var(--d-b2, var(--d-b)); } .gd-z .fn-op { display: inline-flex; align-items: center; justify-content: center; min-width: 52px; height: 28px; padding: 0 8px; border-radius: 8px; font-size: 12.5px; font-weight: 700; }
.gd-cp { display: inline-grid; place-items: center; min-width: 46px; height: 28px; padding: 0 9px; border-radius: 8px; font: 700 12.5px/1 Inter, sans-serif; white-space: nowrap; } .gd-cp.m { font-size: 11.5px; } .gd-cp.z { background: rgba(52,211,153,.16); color: var(--gz); box-shadow: inset 0 0 0 1px rgba(52,211,153,.4); } .gd-cp.c { background: color-mix(in srgb, var(--d-c) 17%, transparent); color: var(--gc2); } .gd-cp.p { background: rgba(148,163,184,.16); color: var(--d-d); text-decoration: line-through; } .gd-cp.t { text-decoration: none; font-size: 16px; } .gd-cp.o { background: rgba(251,191,36,.19); color: var(--go); }
.gd-pt { font-size: 13px; color: var(--d-t); } .gd-pt.r { color: #f87171; } .gd-pt.y { color: #fbbf24; } .gd-pt.c { color: var(--d-c); } .gd-sk { font: 800 17px/1 'Plus Jakarta Sans', Inter, sans-serif; } .gd-sk.z { color: var(--d-zals); } .gd-ad { display: inline-flex; gap: 6px; } .gd-ad u { width: 10px; height: 10px; border-radius: 50%; background: var(--d-c); text-decoration: none; } .gd-ad u.t { background: none; box-shadow: inset 0 0 0 2px var(--d-c); } .gd-ad u.n { background: rgba(148,163,184,.35); }
.gd-st { display: inline-block; width: 46px; height: 28px; border-radius: 9px; background: color-mix(in srgb, var(--d-c) 16%, transparent); border: 1px solid var(--d-b); border-top: 3px solid var(--d-c); border-right: 3px solid var(--d-c); } .gd-qz, .gd-zi { display: inline-grid; place-items: center; width: 32px; height: 32px; border-radius: 10px; border: 1px solid var(--d-b); background: var(--d-seg); color: var(--d-c); } .gd-qz { width: 26px; height: 26px; border-radius: 50%; border-color: var(--d-seg-loks); font: 700 14px/1 Inter, sans-serif; }
/* detalizēti */
.gd-ac { border: 1px solid var(--d-b); border-radius: 17px; background: var(--d-galva); overflow: hidden; } .gd-ac + .gd-ac { margin-top: 11px; } .gd .gd-ac > button { display: flex; align-items: center; justify-content: space-between; gap: 14px; width: 100%; padding: 17px 19px; font-weight: 700; font-size: 15.5px; } .gd .gd-ac > button:hover { background: var(--d-seg-h); } .gd-ac > button small { margin-left: 11px; font-weight: 500; font-size: 13.5px; color: var(--d-d); } .gd-ac > button .gd-ic { color: var(--d-c); transition: transform .2s; } .gd-ac.at > button .gd-ic { transform: rotate(180deg); } .gd-ac > div { display: none; padding: 3px 19px 22px; } .gd-ac.at > div { display: block; }
.gd-so { list-style: none; display: grid; gap: 14px; counter-reset: s; } .gd-so li { display: grid; grid-template-columns: 27px minmax(0, 1fr); gap: 14px; font-size: 15px; line-height: 1.55; color: var(--d-m); max-width: 760px; } .gd-so li b { color: var(--d-t); } .gd-ac h4, .gd-vg { margin: 20px 0 13px !important; font: 700 15px/1.3 Inter, sans-serif !important; color: var(--d-c); } .gd-ac > div > h4:first-child { margin-top: 2px !important; }
.gd-q { border-top: 1px solid var(--d-b); } .gd-q:first-of-type { border-top: 0; } .gd .gd-q > button { display: flex; align-items: center; justify-content: space-between; gap: 14px; width: 100%; padding: 14px 2px; font-weight: 600; font-size: 15px; line-height: 1.4; } .gd .gd-q > button:hover { color: var(--d-c); } .gd-q > button .gd-ic { width: 16px; height: 16px; color: var(--d-d); transition: transform .2s; } .gd-q.at > button .gd-ic { transform: rotate(180deg); } .gd-q p { display: none; margin: -3px 0 16px; padding: 0 30px 0 2px; max-width: 760px; color: var(--d-m); font-size: 15px; } .gd-q.at p { display: block; }
.gd-va { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 330px), 1fr)); gap: 0 30px; } .gd-va > div { display: grid; grid-template-columns: 104px minmax(0, 1fr); gap: 12px; padding: 10px 0; border-top: 1px solid var(--d-b2); font-size: 14px; line-height: 1.45; } .gd-va b { font-weight: 700; } .gd-va span { color: var(--d-m); }
.gd-re { display: grid; gap: 9px; } .gd .gd-re button { display: grid; grid-template-columns: 38px minmax(0, 1fr) auto; gap: 14px; align-items: center; width: 100%; padding: 13px 16px; border: 1px solid var(--d-b); border-radius: 15px; background: var(--d-galva); } .gd .gd-re button:hover { border-color: var(--d-seg-loks); } .gd-re .gd-hi { width: 38px; height: 38px; border-radius: 12px; } .gd-re .gd-hi .gd-ic { width: 18px; height: 18px; } .gd-re b { display: block; font-size: 15px; line-height: 1.35; } .gd-re small { display: block; margin-top: 2px; font-size: 13.5px; line-height: 1.45; color: var(--d-m); } .gd-re em { font-style: normal; font-size: 12.5px; color: var(--d-d); white-space: nowrap; } .gd mark { background: color-mix(in srgb, var(--d-c) 30%, transparent); color: inherit; border-radius: 3px; } .gd-tk { padding: 26px 4px; color: var(--d-d); }
/* ---------- vienkāršotās bildes: viss mērogojas līdzi platumam (cqw) ---------- */
.gd-b { position: relative; container-type: inline-size; aspect-ratio: 16/10.4; border-radius: 17px; border: 1px solid var(--gl); background: var(--gk); overflow: hidden; user-select: none; -webkit-user-select: none; } .gd-in { position: absolute; inset: 0; padding: 3.2cqw 4.8cqw 2.6cqw 5.4cqw; font: 600 2.1cqw/1.2 Inter, sans-serif; color: var(--d-t); }
.gd-sg { display: inline-flex; padding: .5cqw; border-radius: 1.5cqw; border: 1px solid var(--gl); background: var(--d-seg); } .gd-sg i { padding: 1cqw 1.5cqw; border-radius: 1.1cqw; color: var(--d-m); font-size: 1.75cqw; white-space: nowrap; } .gd-sg i.on { background: color-mix(in srgb, var(--d-c) 17%, transparent); box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--d-c) 42%, transparent); color: var(--d-t); }
.gd-rw { display: flex; align-items: center; gap: 1.4cqw; } .gd-kr { border: 1px solid var(--gl); border-radius: 2cqw; background: var(--gc); } .gd-li { height: 7.1cqw; padding: 0 1.6cqw; border-top: 1px solid var(--gl); } .gd-li.on { background: color-mix(in srgb, var(--d-c) 14%, transparent); box-shadow: inset .5cqw 0 0 var(--d-c); } .gd-li.w { background: rgba(251,133,133,.12); }
.gd-av { flex: none; width: 4.2cqw; height: 4.2cqw; border-radius: 50%; background: #64748b; position: relative; overflow: hidden; } .gd-av::before { content: ""; position: absolute; left: 27%; top: 17%; width: 46%; height: 42%; border-radius: 50%; background: #f1d3ba; } .gd-av::after { content: ""; position: absolute; left: 14%; top: 66%; width: 72%; height: 60%; border-radius: 50%; background: rgba(255,255,255,.9); } .gd-av.y { background: #d99a14; } .gd-av.g { background: #0b7a55; } .gd-av.r { background: #b3202f; } .gd-av.b { background: #1d4fbf; } .gd-av.v { background: #6d3fc4; } .gd-av.k { border-radius: 28%; } .gd-av.k::before, .gd-av.k::after { display: none; } .gd-pu { flex: none; width: 1.7cqw; height: 1.7cqw; border-radius: 50%; }
.gd-br { flex: none; display: block; height: 1.15cqw; border-radius: 1cqw; background: var(--gp); } .gd-tx { flex: 1; min-width: 0; } .gd-tx .gd-br + .gd-br { margin-top: .8cqw; opacity: .5; } .gd-ch { flex: none; display: inline-grid; place-items: center; height: 3.2cqw; min-width: 4.6cqw; padding: 0 .7cqw; border-radius: .9cqw; font-size: 1.45cqw; font-weight: 700; white-space: nowrap; } .gd-ch.z { background: rgba(52,211,153,.18); color: var(--gz); box-shadow: inset 0 0 0 1px rgba(52,211,153,.42); } .gd-ch.c { background: color-mix(in srgb, var(--d-c) 17%, transparent); color: var(--gc2); } .gd-ch.o { background: rgba(251,191,36,.19); color: var(--go); } .gd-ch.p { background: rgba(148,163,184,.15); color: var(--d-d); } .gd-ch.s { background: rgba(248,113,113,.17); color: var(--gs); } .gd-ch.n { color: var(--d-d); opacity: .5; } .gd-ch.v { background: rgba(167,139,250,.2); color: var(--d-v); }
.gd-pl { color: var(--gv); font-weight: 800; } .gd-mi { color: var(--gs); font-weight: 800; } .gd-dm { color: var(--d-d); } .gd-ls { font-size: 1.4cqw; letter-spacing: .1em; font-weight: 700; } .gd-po { flex: none; display: inline-grid; place-items: center; height: 4.6cqw; padding: 0 2cqw; border-radius: 1.4cqw; border: 1px solid color-mix(in srgb, var(--d-c) 42%, transparent); background: color-mix(in srgb, var(--d-c) 11%, transparent); color: var(--d-c); font-size: 1.75cqw; font-weight: 700; white-space: nowrap; } .gd-po.f { background: var(--d-c); color: #04122b; } html.gaiss .gd-po.f { color: #fff; } .gd-ib { flex: none; display: grid; place-items: center; width: 5cqw; height: 5cqw; border-radius: 1.4cqw; border: 1px solid var(--gl); background: var(--d-seg); color: var(--d-c); } .gd-ib .gd-ic { width: 2.4cqw; height: 2.4cqw; }
.gd .gd-dz { position: absolute; z-index: 4; transform: translate(-50%, -50%); width: 3.9cqw; height: 3.9cqw; min-width: 20px; min-height: 20px; border-radius: 50%; display: grid; place-items: center; background: var(--d-c); color: #04122b; font: 800 max(11px, 1.9cqw)/1 Inter, sans-serif; box-shadow: 0 0 0 .45cqw color-mix(in srgb, var(--d-c) 26%, transparent), 0 .4cqw 1.4cqw rgba(0,0,0,.35); cursor: pointer; } .gd-vt { position: absolute; z-index: 3; border: 2px solid var(--d-c); border-radius: 1.6cqw; box-shadow: 0 0 0 200cqw rgba(2,2,30,.55); opacity: 0; transition: opacity .15s; pointer-events: none; } html.gaiss .gd-vt { box-shadow: 0 0 0 200cqw rgba(15,35,80,.38); } .gd-vt.on { opacity: 1; }
/* kustīgās darbības */
.gd-da { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 270px), 1fr)); gap: 22px; } .gd-da figure { min-width: 0; } .gd-l { aspect-ratio: 16/9; cursor: pointer; } .gd-da figcaption { margin-top: 11px; font-size: 14px; line-height: 1.4; min-height: 58px; } .gd-da figcaption b { display: block; font-weight: 700; font-size: 15px; } .gd-da figcaption span { color: var(--d-m); } .gd-pr { display: flex; gap: 5px; margin-top: 10px; } .gd-pr i { flex: 1; height: 3px; border-radius: 3px; background: rgba(148,163,184,.25); } .gd-pr i.on { background: var(--d-c); }
.gd-sl { position: absolute; inset: 0; padding: 3.2cqw; font: 600 3.1cqw/1.25 Inter, sans-serif; color: var(--d-t); opacity: 0; transition: opacity .28s; pointer-events: none; display: grid; align-content: center; } .gd-sl > div { width: calc(100% / var(--m, 1)); min-width: 0; transform: scale(var(--m, 1)); transform-origin: 0 50%; } .gd-sl.on { opacity: 1; } .gd-l .gd-av { width: 7cqw; height: 7cqw; } .gd-l .gd-po { height: 8.4cqw; font-size: 3.2cqw; border-radius: 2.2cqw; padding: 0 3.4cqw; } .gd-l .gd-ch { height: 5.6cqw; min-width: 8.4cqw; font-size: 2.6cqw; border-radius: 1.5cqw; padding: 0 1.4cqw; } .gd-l .gd-br { height: 1.9cqw; } .gd-l .gd-sg i { font-size: 2.9cqw; padding: 1.6cqw 2.3cqw; } .gd-l .gd-kr { border-radius: 3cqw; } .gd-l .gd-ls { font-size: 2.4cqw; } .gd-l .gd-li { height: 11cqw; padding: 0 2.4cqw; } .gd-l .gd-li:first-child { border-top: 0; } .gd-l .gd-ib { width: 9cqw; height: 9cqw; border-radius: 2.4cqw; } .gd-l .gd-ib .gd-ic { width: 4.4cqw; height: 4.4cqw; } .gd-l small { font-size: 2.4cqw; color: var(--d-d); } .gd-vi { font-size: 4.4cqw; font-weight: 700; margin-bottom: 2cqw; }
.gd-ku { position: absolute; z-index: 6; left: 0; top: 0; width: 6cqw; height: 6cqw; opacity: 0; transition: transform .75s cubic-bezier(.4,.1,.2,1), opacity .2s; pointer-events: none; } .gd-ku svg { width: 100%; height: 100%; filter: drop-shadow(0 .3cqw .5cqw rgba(0,0,0,.45)); } .gd-ku::after { content: ""; position: absolute; left: -3cqw; top: -3cqw; width: 8cqw; height: 8cqw; border-radius: 50%; border: .5cqw solid var(--d-c); opacity: 0; } .gd-ku.kl::after { animation: gd-kl .5s ease-out; } @keyframes gd-kl { 0% { opacity: .9; transform: scale(.3); } 100% { opacity: 0; transform: scale(1.5); } } .gd-l .gd-hv { background: color-mix(in srgb, var(--d-c) 14%, transparent) !important; } .gd-pz { position: absolute; z-index: 7; right: 10px; bottom: 10px; display: none; place-items: center; width: 34px; height: 34px; border-radius: 50%; background: rgba(2,2,30,.75); color: #fff; } .gd-pz svg { width: 14px; height: 14px; fill: currentColor; } figure.st .gd-pz { display: grid; }
@media (max-width: 1000px) { .gd { grid-template-columns: minmax(0, 1fr); gap: 16px; } .gd-m { top: max(0px, calc(var(--tb-top, 0px) - 7px)); z-index: 30; display: flex; gap: 6px; margin: 0 -12px; padding: 9px 12px; overflow-x: auto; background: var(--gd-m, var(--d-galva)); border-bottom: 1px solid var(--d-b); scrollbar-width: none; } .gd-m::-webkit-scrollbar, .gd-m hr { display: none; } .gd .gd-m > button { flex: none; min-height: 40px; white-space: nowrap; gap: 8px; } .gd-me { margin-bottom: 20px; } }
@media (max-width: 860px) { .gd-k { grid-template-columns: minmax(0, 1fr); gap: 14px; } .gd-da figcaption { min-height: 0; } } @media (max-width: 560px) { .gd-h { flex-wrap: wrap; } .gd .gd-h h3 { font-size: 22px !important; } .gd-h > div { flex: 1 1 60%; } .gd a.nav-a.gd-go { width: 100%; } .gd-hi { width: 44px; height: 44px; } .gd-z { grid-template-columns: 104px minmax(0, 1fr); } .gd-va > div { grid-template-columns: 88px minmax(0, 1fr); } .gd .gd-re button { grid-template-columns: 38px minmax(0, 1fr); } .gd-re em { display: none; } }
@media (prefers-reduced-motion: reduce) { .gd-ku, .gd-sl { transition: none; } .gd-ku.kl::after { animation: none; } }
</style>"""

FAN_GD_JS = r"""
function gd(w, d) {
  var V = '__V__', S = { s: 'st', q: '', at: {} }, IZN = '', D = null, R = null, io = null, T = [];
  if (w.__nhlGd) { S = w.__nhlGd.stav(); IZN = w.__nhlGd.izn(); w.__nhlGd.beigt(); }
  function esc(t) { return String(t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function norm(t) { return String(t).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[\u2019\u2018]/g, "'"); }
  var IK = { st: '<path d="M6 4l13 8-13 8z"/>', ov: '<path d="M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0zM7 6H4a3 3 0 0 0 3 4M17 6h3a3 3 0 0 1-3 4"/>', mt: '<circle cx="9" cy="8" r="3.4"/><path d="M3 20c0-3.300 2.700-5.600 6-5.600s6 2.300 6 5.600M16 5a3.400 3.400 0 0 1 0 6.500M18 14.800c2 .8 3 2.700 3 5.200"/>', pk: '<circle cx="9" cy="8" r="3.4"/><path d="M3 20c0-3.300 2.700-5.600 6-5.600s6 2.300 6 5.600M19 8v6M16 11h6"/>',
    tr: '<path d="M7 4v14M7 18l-3-3M7 18l3-3M17 20V6M17 6l-3 3M17 6l3 3"/>', bs: '<path d="M4 17l5-6 4 3 7-8M15 6h5v5"/>', sc: '<rect x="4" y="5" width="16" height="16" rx="2.500"/><path d="M4 10h16M9 3v4M15 3v4"/>', fc: '<rect x="5" y="3" width="14" height="18" rx="2.500"/><circle cx="12" cy="10" r="2.600"/><path d="M8.500 17c.5-2 1.800-3 3.500-3s3 1 3.500 3"/>', zi: '<path d="M12 3l2.600 5.600 6 .7-4.500 4.100 1.200 6-5.300-3-5.300 3 1.200-6L3.400 9.300l6-.7z"/>',
    va: '<path d="M4 19L8.500 6 13 19M5.600 15h5.800M16 12.500a2.800 2.800 0 1 1 0 5.600 2.800 2.800 0 0 1 0-5.600M18.800 12.500v5.800"/>', qu: '<circle cx="12" cy="12" r="9"/><path d="M9.500 9.300a2.600 2.600 0 1 1 3.700 2.400c-.8.4-1.200 1-1.200 1.900M12 17h.01"/>', up: '<path d="M6 9l6 6 6-6"/>', me: '<circle cx="11" cy="11" r="6.500"/><path d="M16 16l4.500 4.500"/>', x: '<path d="M6 6l12 12M18 6L6 18"/>',
    at: '<path d="M20 11a8 8 0 1 0-.7 4.500M20 5v6h-6"/>', pu: '<rect x="3.500" y="6" width="17" height="14" rx="2"/><path d="M3.500 10h17M8 3.500V8M16 3.500V8M12 13v4M7.500 13.500v3M16.500 13.500v3"/>', ie: '<circle cx="12" cy="12" r="3.200"/><path d="M12 3v2.600M12 18.400V21M3 12h2.600M18.400 12H21M5.600 5.600l1.900 1.900M16.500 16.500l1.900 1.900M18.400 5.600l-1.900 1.900M7.500 16.500l-1.900 1.900"/>', so: '<path d="M8 5v14M8 19l-3-3M8 19l3-3M16 19V5M16 5l-3 3M16 5l3 3"/>', pl: '<path d="M12 5v14M5 12h14"/>', ok: '<path d="M5 12.500l4.500 4.500L19 7.500"/>' };
  function ik(k) { return '<svg class="gd-ic" viewBox="0 0 24 24" aria-hidden="true">' + IK[k] + '</svg>'; }

  // ---------------- būvklucīši vienkāršotajām bildēm (izmēri – cqw, bilde mērogojas pati) ----------------
  function av(c, s) { return '<span class="gd-av ' + c + '"' + (s ? ' style="width:' + s + 'cqw;height:' + s + 'cqw"' : '') + '></span>'; }
  function br(p, o, s) { return '<span class="gd-br" style="width:' + p + '%;' + (o ? 'opacity:' + o + ';' : '') + (s || '') + '"></span>'; }
  function ch(c, t, s) { return '<span class="gd-ch ' + c + '"' + (s ? ' style="' + s + '"' : '') + '>' + t + '</span>'; }
  function rw(h, s, a) { return '<div class="gd-rw"' + (s ? ' style="' + s + '"' : '') + (a || '') + '>' + h + '</div>'; }
  function kr(h, s, a) { return '<div class="gd-kr" style="' + (s || '') + '"' + (a || '') + '>' + h + '</div>'; }
  function sg(L, on, a) { return '<span class="gd-sg"' + (a || '') + '>' + L.map(function (x, i) { return '<i class="' + (i === on ? 'on' : '') + (x.charAt(0) === '#' ? ' ' + x.slice(1, 3) : '') + '">' + x.replace(/^#../, '') + '</i>'; }).join('') + '</span>'; }
  function po(t, k, s, a) { return '<span class="gd-po ' + (k || '') + '"' + (s ? ' style="' + s + '"' : '') + (a || '') + '>' + t + '</span>'; }
  function li(c, t, v, k) { return '<div class="gd-rw gd-li ' + (k || '') + '">' + av(c) + '<span class="gd-tx">' + t + '</span>' + v + '</div>'; }          // saraksta rinda
  function bt(p) { return br(p) + br(p * .6); }                                                                                                       // vārda vietā – strīpiņas
  function g(n, r) { return ' data-g="' + n + '"' + (r ? ' data-gr="1"' : ''); }                                                                      // bildes daļa ar numuru
  function ib(k, a) { return '<span class="gd-ib"' + (a || '') + '>' + ik(k) + '</span>'; }
  function kv(c, t, v, k) { return li(c + ' k', t, v, k); }                                                                                            // tas pats, bet komanda vai līga (krāsains kvadrāts)
  var SV = 'flex:none;width:6cqw;text-align:right';

  // ---------------- lapu bildes: data-g – kura daļa (tā pati kārtība kā FAN_GD_DALAS) ----------------
  function bilde(k) {
    var DN = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
    if (k === 'st') return '<div style="font-size:2.900cqw;font-weight:700;margin:1cqw 0 3.200cqw">Team settings</div>' + sg(['ESPN league', 'Enter roster by hand'], 0, g(0))
      + rw('<span class="gd-kr" style="flex:1;height:7cqw;display:flex;align-items:center;padding:0 2cqw;color:var(--d-m)"' + g(1) + '>fantasy.espn.com/hockey/league?leagueId=1204…</span>' + po('Connect', 'f', 'height:7cqw;font-size:2.100cqw;padding:0 3cqw', g(2, 1)), 'margin-top:5.400cqw')
      + '<div style="margin-top:6.200cqw"' + g(3) + '><b style="font-size:2.300cqw">Which team is yours?</b>' + rw(['Janis’s Scary Team', 'Kalvis’s Top-Notch', 'Agris’s Astounding'].map(function (x, i) { return '<span class="gd-po" style="height:5.600cqw' + (i ? ';color:var(--d-m);border-color:var(--gl);background:none' : '') + '">' + x + '</span>'; }).join(''), 'margin-top:1.900cqw') + '</div>'
      + kr(rw('<b class="gd-pl" style="font-size:3cqw">✓</b><span>Roster, scoring and opponent are loaded</span>'), 'margin-top:6.200cqw;padding:2.400cqw;border-color:rgba(52,211,153,.4)');
    if (k === 'ov') return kr(rw('<span class="gd-tx"><b style="font-size:2.700cqw">Tonight</b><span class="gd-dm" style="display:block;margin-top:.8cqw;font-size:1.600cqw">11 games · first puck 02:00</span></span><span class="gd-rw" style="align-items:flex-end;height:6.500cqw;gap:.9cqw">' + [40, 90, 6, 6, 6, 90, 60].map(function (h) { return '<i style="width:3.600cqw;height:' + h + '%;border-radius:.6cqw;background:' + (h < 70 && h > 10 ? 'var(--gv)' : 'var(--gp)') + '"></i>'; }).join('') + '</span>', 'height:10cqw;padding:0 2cqw'), '', g(0))
      + '<div style="display:grid;grid-template-columns:1fr 1fr;gap:1.800cqw;margin-top:1.800cqw"' + g(1) + '>' + [['var(--d-c)', '4.7 – 5.3', '44%', '7 – 3', '2 G · 3 A'], ['var(--d-v)', '89.4 – 76.2', '76%', '31.2 – 24.6', '4.2 pts']].map(function (x) { return '<div class="gd-kr" style="padding:1.500cqw 2cqw 0;overflow:hidden;background:color-mix(in srgb,' + x[0] + ' 13%,var(--gc));border:.3cqw solid color-mix(in srgb,' + x[0] + ' 45%,transparent)">' + rw(br(44) + '<b style="font-size:1.700cqw;color:' + x[0] + '">Win ' + x[2] + '</b>', 'justify-content:space-between') + '<b style="display:block;margin:1.100cqw 0 .9cqw;font-size:3cqw">' + x[1] + '</b>' + br(60, .5) + '<div class="gd-rw" style="justify-content:space-between;height:4.200cqw;margin:1.300cqw -2cqw 0;padding:0 2cqw;border-top:1px solid var(--gl);font-size:1.500cqw"' + g(2) + '><span class="gd-dm">LAST NIGHT</span><b>' + x[3] + '</b><b style="color:var(--go)">' + x[4] + '</b></div></div>'; }).join('') + '</div>'
      + [['NOW', '#f87171', 'Start tonight: Jack Hughes', 'Fix lineup ›'], ['BEFORE PUCK', '#fbbf24', 'Add McAvoy, drop Cozens', 'Open ›'], ['THIS WEEK', 'var(--d-c)', 'Best move: add Hutson', 'Open ›']].map(function (x, i) { return '<div style="margin-top:' + (i ? .9 : 1.500) + 'cqw"' + g(3 + i) + '><span class="gd-ls" style="color:' + x[1] + '">● ' + x[0] + '</span>' + kr(rw('<span class="gd-tx">' + x[2] + '</span><span class="gd-rw"' + (i === 2 ? g(6, 1) : '') + '>' + po(x[3], '', 'height:3.900cqw') + '<span class="gd-dm">×</span></span>', 'height:5.500cqw;padding:0 1.500cqw'), 'margin-top:.4cqw') + '</div>'; }).join('');
    if (k === 'mt') {
      var KL = 'flex:none;width:6.600cqw;text-align:center', PR = 'flex:none;width:6cqw;text-align:right', RI = [['y', 46, ['', 'c:NYR', '', 'c:BUF', 'c:BOS'], '7.7'], ['r', 38, ['', 'c:CBJ', '', 'c:TOR', 'o:DAL'], '6.5'], ['g', 52, ['', 'c:LAK', '', '', 'c:ANA'], '2.6']];
      return rw('<span class="gd-kr gd-rw" style="width:33cqw;height:7.200cqw;padding:0 1.500cqw;background:color-mix(in srgb,var(--d-c) 14%,var(--gc))"' + g(0) + '><span class="gd-ch" style="background:#d3203a;color:#fff">ESPN</span><span class="gd-tx">' + bt(70) + '</span><span class="gd-dm">▾</span></span><span style="flex:1"></span>' + sg(['This week', 'Next week'], 0, g(1)) + '<span class="gd-rw" style="gap:.8cqw"' + g(2, 1) + '>' + ib('at') + ib('pu') + ib('ie') + '</span>')
        + '<div style="display:grid;grid-template-columns:1.950fr 1fr;gap:1.800cqw;margin-top:1.900cqw">' + kr('<div' + g(3) + '><div style="text-align:center"><b class="gd-pl" style="font-size:4.300cqw">89.4</b> <span class="gd-dm">vs</span> <b style="font-size:4.300cqw">76.2</b></div>' + rw(ch('c', '76% win chance', 'padding:0 1.100cqw') + ch('o', 'Open slots 8', 'padding:0 1.100cqw') + ch('p', 'Goalie starts 2', 'padding:0 1.100cqw'), 'justify-content:center;margin-top:1.200cqw;gap:.8cqw') + '</div><div class="gd-rw" style="margin-top:1.600cqw;gap:.7cqw"' + g(4) + '>' + DN.map(function (x, i) { var v = { 1: '26.0', 5: '30.0', 6: '25.8' }[i]; return '<span class="gd-kr" style="flex:1;min-width:0;border-radius:1cqw;padding:.9cqw 0;text-align:center;font-size:1.300cqw;' + (v ? '' : 'opacity:.45') + '"><span class="gd-dm">' + x + '</span><b style="display:block;margin-top:.4cqw;font-size:1.600cqw">' + (v || '–') + '</b></span>'; }).join('') + '</div>', 'padding:1.700cqw')
        + '<div' + g(5, 1) + '><b style="font-size:2.200cqw">Action feed</b>' + [['#f87171', 'NOW', 84], ['#fbbf24', 'BEFORE PUCK', 72]].map(function (x) { return '<div class="gd-ls" style="color:' + x[0] + ';margin:1.100cqw 0 .6cqw">● ' + x[1] + '</div>' + kr('<div class="gd-tx">' + bt(x[2]) + '</div>', 'padding:1.500cqw 1.400cqw;border-radius:1.300cqw'); }).join('') + '</div></div>'
        + kr('<div class="gd-rw gd-dm" style="gap:0;height:3.800cqw;padding:0 1.600cqw;font-size:1.400cqw"><span class="gd-tx">Roster</span>' + ['Mon', 'Tue', 'Thu', 'Sat', 'Sun'].map(function (x) { return '<span style="' + KL + '">' + x + '</span>'; }).join('') + '<span style="' + PR + '">Proj</span></div>'
          + RI.map(function (x) { return '<div class="gd-rw gd-li" style="gap:0;height:5.700cqw">' + av(x[0]) + '<span class="gd-tx" style="margin-left:1.400cqw">' + bt(x[1]) + '</span>' + x[2].map(function (c) { return '<span style="' + KL + '">' + (c ? ch(c.charAt(0), c.slice(2)) : '<span class="gd-dm">·</span>') + '</span>'; }).join('') + '<b style="' + PR + '">' + x[3] + '</b></div>'; }).join('')
          + '<div class="gd-rw" style="gap:0;height:4.400cqw;padding:0 1.600cqw;border-top:1px solid var(--gl);background:rgba(251,191,36,.08);font-size:1.600cqw"' + g(7) + '><b class="gd-tx" style="color:var(--go)">Open slots</b>' + ['', '3', '', '1', '4'].map(function (x) { return '<span style="' + KL + '">' + (x ? ch('o', x, 'height:2.800cqw;min-width:2.800cqw') : '') + '</span>'; }).join('') + '<span style="' + PR + '"></span></div>', 'margin-top:1.900cqw;overflow:hidden', g(6));
    }
    if (k === 'pk') return rw(sg(['Tonight', 'This week', 'Next week', 'Season'], 1, g(0)) + sg(['All', 'F', 'D', 'Goalies'], 0), 'justify-content:space-between')
      + kr(rw('<span class="gd-tx">Best 2 moves together <b class="gd-pl" style="font-size:2.500cqw">+7.3</b></span>' + av('y') + av('b') + po('Try all'), 'height:7cqw;padding:0 1.600cqw'), 'margin-top:1.800cqw;border-color:rgba(52,211,153,.38);background:color-mix(in srgb,var(--d-c) 8%,var(--gc))', g(1))
      + '<div style="display:grid;grid-template-columns:1.720fr 1fr;gap:1.800cqw;margin-top:1.800cqw;height:38.600cqw"><div class="gd-kr" style="overflow:hidden;position:relative"' + g(2) + '><div class="gd-rw gd-dm" style="height:4.400cqw;padding:0 1.600cqw;font-size:1.450cqw"><span class="gd-tx">Free agent</span>' + ['Tue', 'Sat', 'Sun'].map(function (x) { return '<span style="width:4.600cqw;text-align:center">' + x + '</span>'; }).join('') + '<span style="' + SV + '">For you</span></div>'
      + [['y', 56, ['z:NYI', 'c:NYI', 'z:NJD'], '+4.9', 'on'], ['r', 44, ['z:CBJ', 'c:TOR', 'c:DAL'], '+4.2'], ['g', 52, ['z:MIN', 'n:·', 'z:BOS'], '+3.6'], ['b', 40, ['z:NYR', 'p:BUF', 'c:STL'], '+3.1'], ['v', 50, ['n:·', 'z:WSH', 'z:EDM'], '+2.8']].map(function (x) { return li(x[0], bt(x[1]), x[2].map(function (c) { return ch(c.charAt(0), c.slice(2)); }).join('') + '<b class="gd-pl" style="' + SV + '">' + x[3] + '</b>', x[4]); }).join('') + '<span style="position:absolute;right:.6cqw;top:.6cqw;bottom:.6cqw;width:7.800cqw"' + g(3, 1) + '></span></div>'
      + kr(rw(av('y') + br(52)) + '<div class="gd-pl" style="font-size:5cqw;line-height:1.100;margin-top:1.200cqw">+4.9 <span class="gd-dm" style="font-size:1.600cqw;font-weight:600">points this week</span></div><div style="margin-top:1.500cqw"' + g(4, 1) + '><div class="gd-ls gd-dm">WHO GOES</div>' + ['r', 'b', 'g'].map(function (x, i) { return '<div class="gd-rw" style="height:5.200cqw;padding:0 1cqw;margin-top:.8cqw;border-radius:1.200cqw;border:1px solid ' + (i ? 'var(--gl)' : 'rgba(251,133,133,.6)') + ';background:' + (i ? 'none' : 'rgba(251,133,133,.12)') + '">' + av(x, 3.400) + '<span class="gd-tx">' + br(74 - i * 12) + '</span><b class="gd-pl" style="font-size:1.700cqw">+' + ['4.9', '3.1', '1.4'][i] + '</b></div>'; }).join('') + '</div>' + po('Try in my lineup', 'f', 'width:100%;margin-top:1.500cqw', g(5, 1)), 'padding:1.800cqw') + '</div>';
    if (k === 'tr') {
      var pus = function (n, k2, m, L, j) { return kr('<div class="gd-ls" style="padding:1.700cqw 1.500cqw 1.200cqw;color:' + k2 + '">' + n + '</div>' + L.map(function (x, i) { return li(x[0], bt(x[1]), '<b style="font-size:1.900cqw">' + x[2] + '</b><span class="gd-ib" style="width:3.200cqw;height:3.200cqw;border-radius:50%;' + (m[i] ? 'background:' + k2 + ';color:#04122b;border:0' : '') + '">' + (m[i] ? ik('ok') : ik('pl')) + '</span>', m[i] ? j : ''); }).join(''), 'overflow:hidden', g(n === 'YOU GIVE' ? 1 : 2, n !== 'YOU GIVE')); };
      return rw('<span class="gd-ls gd-dm">TRADE WITH</span>' + ['All teams', 'MMT', 'KTT', 'AAT'].map(function (x, i) { return '<span class="gd-po" style="border-radius:9cqw;' + (i === 2 ? '' : 'color:var(--d-m);border-color:var(--gl);background:none') + '">' + x + '</span>'; }).join(''), '', g(0)) + '<div style="display:grid;grid-template-columns:1fr 1.060fr 1fr;gap:1.500cqw;margin-top:2cqw;height:51.500cqw">'
        + pus('YOU GIVE', '#fb8585', [0, 1, 0, 1, 0, 0], [['y', 60, '145'], ['g', 50, '109'], ['r', 64, '102'], ['b', 46, '95'], ['v', 56, '94'], ['g', 48, '90']], 'w')
        + kr('<b class="gd-pl" style="font-size:3cqw">Both teams win</b><div style="position:relative;height:1.300cqw;margin:4.600cqw 0 4cqw;border-radius:2cqw;background:linear-gradient(90deg,rgba(248,113,113,.5),var(--gp) 45% 55%,rgba(52,211,153,.55))"><i style="position:absolute;left:62%;top:-.7cqw;width:2.700cqw;height:2.700cqw;border-radius:50%;background:var(--d-v)"></i><i style="position:absolute;left:80%;top:-.7cqw;width:2.700cqw;height:2.700cqw;border-radius:50%;background:var(--d-c)"></i><b style="position:absolute;left:74%;top:-3.600cqw;font-size:1.700cqw">You +44</b><b style="position:absolute;left:54%;top:2.600cqw;font-size:1.700cqw">Them +11</b></div>'
          + '<div class="gd-ls" style="color:var(--gs);margin-bottom:.8cqw">YOU GIVE</div>' + rw(av('g', 3.600) + av('b', 3.600)) + '<div class="gd-ls" style="color:var(--gv);margin:1.800cqw 0 .8cqw">YOU GET</div>' + rw(av('r', 3.600)) + '<div style="margin-top:2.200cqw;font-size:1.700cqw;font-weight:700">Your lineup, week by week</div>' + ['Dec 28', 'Jan 4', 'Jan 11'].map(function (x, i) { return rw('<span class="gd-dm" style="width:7cqw;font-size:1.500cqw">' + x + '</span><span class="gd-tx" style="height:1.100cqw;border-radius:1cqw;background:var(--gp);position:relative"><i style="position:absolute;left:50%;top:0;height:100%;width:' + [14, 8, 26][i] + '%;border-radius:1cqw;background:var(--gv)"></i></span><b class="gd-pl" style="font-size:1.600cqw">+' + ['5.3', '2.6', '9.5'][i] + '</b>', 'margin-top:1.200cqw'); }).join('') + po('Copy offer', 'f', 'width:100%;margin-top:2.200cqw'), 'padding:1.800cqw', g(3, 1))
        + pus('YOU GET', '#34d399', [0, 0, 1, 0, 0, 0], [['v', 58, '127'], ['g', 64, '126'], ['r', 52, '124'], ['y', 48, '117'], ['b', 60, '111'], ['r', 44, '111']], 'on') + '</div>';
    }
    if (k === 'bs') return '<div style="display:grid;grid-template-columns:1fr 1fr;gap:2cqw;margin-top:4cqw">' + [['SELL HIGH', 'var(--go)', 'They score more than expected', '#fdba74', 0, [[58, 42, '+11.0'], [50, 50, '+10.1'], [66, 34, '+4.6'], [74, 26, '+4.3'], [80, 20, '+3.0']]], ['BUY LOW', 'var(--gv)', 'Unlucky – the goals should come', '', 1, [[72, 28, '−4.7'], [70, 30, '−2.9'], [68, 32, '−2.8'], [82, 18, '−2.4'], [78, 22, '−2.1']]]].map(function (x) { return kr('<div style="padding:2cqw 1.800cqw 1.600cqw"><div class="gd-ls" style="color:' + x[1] + '">' + x[0] + '</div><b style="display:block;margin-top:.7cqw;font-size:1.900cqw">' + x[2] + '</b></div>' + x[5].map(function (y, i) { return '<div class="gd-rw gd-li" style="height:8.200cqw">' + av(['y', 'r', 'g', 'b', 'v'][i]) + '<span class="gd-tx">' + bt(72) + '</span><span style="width:11cqw"' + (x[4] === 0 && i === 0 ? g(2) : '') + '><span style="display:flex;height:1.300cqw;border-radius:1cqw;overflow:hidden;background:var(--gp)"><i style="width:' + y[0] + '%"></i><i style="width:' + y[1] + '%;background:' + (x[3] || 'repeating-linear-gradient(135deg,var(--gv) 0 .4cqw,transparent .4cqw .8cqw)') + '"></i></span></span><b style="width:5.400cqw;text-align:right;color:' + x[1] + '">' + y[2] + '</b>' + (i < 5 ? po('Find offers', '', 'height:4.400cqw;padding:0 1cqw;font-size:1.450cqw', x[4] === 1 && i === 0 ? g(3, 1) : '') : '') + '</div>'; }).join(''), 'overflow:hidden', g(x[4])); }).join('') + '</div>';
    if (k === 'sc') {
      var K = [['CBJ', ['p:PHI', 'n:MTL', 'n:WSH', 's:EDM'], '4', '2', '3'], ['STL', ['s:FLA', 'n:TBL', '', 'n:NYR'], '3', '2', '2'], ['MTL', ['', 'n:CBJ', 'z:TOR', 's:DAL'], '3', '1', '3', 4], ['NJD', ['', 'h:NYR', 'n:BUF', 'n:BOS'], '3', '1', '3', 1], ['VGK', ['s:CAR', 'z:ANA', 'z:SJS', ''], '3', '1', '2'], ['DAL', ['', 'z:CGY', '', 'n:MTL'], '2', '1', '2']];
      return rw(sg(['This week', 'Next week', 'In 2 weeks'], 0, g(0)) + sg(['For skaters', 'For goalies'], 0, g(4, 1)), 'justify-content:space-between') + kr('<div class="gd-rw" style="height:10.400cqw;padding:0 1.600cqw;gap:1cqw"><span style="width:15cqw" class="gd-dm">32 teams</span><span class="gd-rw" style="flex:1;gap:1cqw"' + g(1) + '>' + [['21', 'Mon', '5 games', 'var(--gv)', 31], ['22', 'Tue', '11 games', 'var(--d-c)', 69], ['26', 'Sat', '11 games', 'var(--d-c)', 69], ['27', 'Sun', '7 games', 'var(--gv)', 44]].map(function (x) { return '<span class="gd-rw" style="flex:1;gap:.9cqw;justify-content:center"><span style="display:grid;place-items:center;width:5.400cqw;height:5.400cqw;border-radius:50%;background:radial-gradient(closest-side,var(--gc) 78%,transparent 80%),conic-gradient(' + x[3] + ' ' + x[4] + '%,var(--gp) 0);font-size:1.800cqw">' + x[0] + '</span><span style="font-size:1.350cqw;line-height:1.350"><span class="gd-dm">' + x[1] + '</span><br>' + x[2] + '</span></span>'; }).join('') + '</span><span class="gd-rw gd-dm" style="width:15cqw;font-size:1.350cqw;gap:0;text-align:center"' + g(5, 1) + '><i style="flex:1">GP</i><i style="flex:1">Light</i><i style="flex:1">Left</i></span></div>'
        + K.map(function (r, j) { return '<div class="gd-rw gd-li" style="gap:1cqw;height:7.100cqw"' + (j === 0 ? g(2) : '') + '><span class="gd-rw" style="width:15cqw;gap:1cqw"><b>' + r[0] + '</b>' + (r[5] ? ch('v', '★ ' + r[5], 'height:2.700cqw;min-width:0', j === 2 ? '' : '') : '') + '</span><span class="gd-rw" style="flex:1;gap:1cqw">' + r[1].map(function (c) { var q = c.charAt(0); return '<span style="flex:1;height:4.400cqw;display:grid;place-items:center;border-radius:1cqw;font-size:1.600cqw;' + (!c ? '' : q === 'z' ? 'background:rgba(52,211,153,.18);color:var(--gz)' : q === 's' ? 'background:rgba(248,113,113,.18);color:var(--gs)' : q === 'h' ? 'background:var(--d-seg);box-shadow:inset 0 0 0 1px #fbbf24' : 'background:rgba(148,163,184,.13)') + '">' + c.slice(2) + '</span>'; }).join('') + '</span><span class="gd-rw" style="width:15cqw;gap:0;text-align:center;font-size:1.700cqw">' + [2, 3, 4].map(function (i) { return '<i style="flex:1">' + r[i] + '</i>'; }).join('') + '</span></div>'; }).join('').replace('<b>MTL</b>', '<b>MTL</b><span data-g="3" data-gr="1" style="position:absolute;margin-left:5cqw;width:5.200cqw;height:3.400cqw"></span>'), 'margin-top:2cqw;overflow:hidden;position:relative');
    }
    if (k === 'fc') return '<div class="gd-kr gd-rw" style="height:6.400cqw;padding:0 2cqw"' + g(0) + '><span class="gd-dm" style="display:flex;align-items:center;gap:1.400cqw">' + ik('me').replace('<svg', '<svg style="width:2.400cqw;height:2.400cqw"') + 'Search any player…</span></div><div style="display:grid;grid-template-columns:2.150fr 1fr;gap:1.800cqw;margin-top:1.800cqw;height:50.600cqw">'
      + kr('<div class="gd-rw" style="gap:2.200cqw"><span style="flex:none;width:13cqw;height:13cqw;border-radius:2cqw;background:linear-gradient(160deg,#d3203a,#8a1525);position:relative;overflow:hidden"><i style="position:absolute;left:31%;top:20%;width:38%;height:42%;border-radius:50%;background:#f1d3ba"></i><i style="position:absolute;left:10%;top:68%;width:80%;height:60%;border-radius:50%;background:#fff"></i></span><span class="gd-tx"' + g(1) + '><b style="font-size:3.300cqw;font-weight:600">Juraj Slafkovský</b><span style="display:flex;align-items:flex-end;gap:1.600cqw;margin-top:1cqw"><b style="font-size:6.400cqw;line-height:1">3.68</b><b class="gd-pl" style="font-size:1.900cqw">▲ 89%</b></span><span class="gd-dm" style="font-size:1.500cqw">FP/G · last 14 days</span></span></div><div style="display:grid;grid-template-columns:1fr 1fr;gap:2.400cqw;margin-top:2.600cqw;padding-top:2cqw;border-top:1px solid var(--gl)"><div' + g(2) + '><div class="gd-dm" style="font-size:1.500cqw">Last 10 games</div><div style="position:relative;display:flex;align-items:flex-end;gap:.7cqw;height:17cqw;margin-top:1.200cqw">' + [20, 58, 28, 22, 70, 84, 42, 96, 60, 24].map(function (h) { return '<i style="flex:1;height:' + h + '%;border-radius:.6cqw .6cqw 0 0;background:var(--d-c);' + (h < 36 ? 'opacity:.4' : '') + '"></i>'; }).join('') + '<i style="position:absolute;left:0;right:0;bottom:36%;border-top:.25cqw dashed var(--d-m)"></i></div></div><div' + g(3) + '><div class="gd-dm" style="font-size:1.500cqw">This week</div><div class="gd-rw" style="gap:.6cqw;margin-top:1.200cqw">' + [['Tue', 'CBJ', ''], ['Thu', '–', ''], ['Sat', 'TOR', 'z'], ['Sun', 'DAL', 's']].map(function (x) { return '<span style="flex:1;padding:1.100cqw 0;border-radius:1.100cqw;text-align:center;font-size:1.300cqw;background:' + (x[2] === 'z' ? 'rgba(52,211,153,.16)' : x[2] === 's' ? 'rgba(248,113,113,.16)' : 'var(--d-seg)') + '"><span class="gd-dm">' + x[0] + '</span><b style="display:block;margin-top:.5cqw;font-size:1.550cqw;color:' + (x[2] === 'z' ? 'var(--gz)' : x[2] === 's' ? 'var(--gs)' : 'inherit') + '">' + x[1] + '</b></span>'; }).join('') + '</div></div></div>', 'padding:2.200cqw;background:linear-gradient(120deg,color-mix(in srgb,#d3203a 24%,var(--gc)),var(--gc) 62%)')
      + kr('<div style="padding:1.400cqw 1.400cqw .6cqw">' + sg(['My team', 'Hot', 'Rising', 'Free'], 0).replace('class="gd-sg"', 'class="gd-sg" style="display:flex;justify-content:space-between"').replace(/<i class="/g, '<i style="padding:.9cqw .7cqw;font-size:1.300cqw" class="') + '</div>' + [['r', 60, '3.68', '89%'], ['b', 50, '2.92', '64%'], ['g', 56, '3.38', '25%'], ['y', 44, '2.62', '17%'], ['v', 52, '2.72', '16%']].map(function (x, i) { return li(x[0], bt(x[1]), '<span style="text-align:right"><b style="font-size:1.800cqw">' + x[2] + '</b><b class="gd-pl" style="display:block;font-size:1.250cqw">▲ ' + x[3] + '</b></span>', i ? '' : 'on').replace('gd-li ', 'gd-li" style="height:8.300cqw'); }).join('').replace(/style="height:8\.300cqw(on)?"/g, function (_, o) { return 'style="height:8.300cqw' + (o ? ';background:color-mix(in srgb,var(--d-c) 14%,transparent)' : '') + '"'; }), 'overflow:hidden', g(4, 1)) + '</div>';
    return '';
  }

  // ---------------- kustīgās darbības: slāņi l, kadri k = [slānis, kursora vieta (klase), klikšķis?, paraksts] ----------------
  function vi(t) { return '<div class="gd-vi">' + t + '</div>'; }
  function galds(L) { return kr(L, 'overflow:hidden'); }
  var VS = function (a, b, p, q) { return kr('<b class="' + (a > b ? 'gd-pl' : '') + '" style="font-size:7cqw">' + a.toFixed(1) + '</b> <span class="gd-dm">vs</span> <b style="font-size:7cqw">' + b.toFixed(1) + '</b><div class="gd-dm" style="font-size:2.600cqw;margin-top:1cqw">win chance ' + (q ? q + '% → ' : '') + '<b class="gd-pl">' + p + '%</b></div>', 'margin-top:2.400cqw;padding:2.600cqw;text-align:center'); };
  function tj(h) { return '<div class="gd-kr" style="padding:2.200cqw 2.600cqw;border-color:color-mix(in srgb,var(--d-c) 50%,transparent);background:color-mix(in srgb,var(--d-c) 12%,var(--gc))"><span style="color:var(--d-c)" class="gd-ls">TRYING</span><div class="gd-rw" style="margin-top:1.200cqw">' + h + '</div></div>'; }
  function lg(k, n, r, a) { return '<div class="gd-kr gd-rw" style="padding:2.400cqw 2.600cqw;background:color-mix(in srgb,' + k + ' 16%,var(--gc));border-color:color-mix(in srgb,' + k + ' 55%,transparent)"' + (a || '') + '><span class="gd-ch" style="background:#d3203a;color:#fff">ESPN</span><span class="gd-tx"><b>' + n + '</b><br><small>' + r + '</small></span><span class="gd-dm">▾</span></div>'; }
  var AIN = {
    con: ['Connect an ESPN league', [
      '<div class="gd-kr" style="overflow:hidden"><div class="gd-rw" style="padding:2cqw 2.400cqw;border-bottom:1px solid var(--gl);gap:1.200cqw"><i class="gd-pu" style="background:#fb7185"></i><i class="gd-pu" style="background:#fbbf24"></i><i class="gd-pu" style="background:#34d399"></i><span class="gd-tx x1" style="margin-left:1cqw;padding:1.500cqw 2cqw;border-radius:5cqw;background:var(--d-seg);font-size:2.700cqw;white-space:nowrap;overflow:hidden"><mark style="padding:.5cqw 0">espn.com/hockey/league?leagueId=1204…</mark></span></div><div style="padding:3cqw 2.400cqw 3.400cqw"><b style="font-size:3.800cqw">Your league on ESPN</b><div class="gd-tx" style="margin-top:2cqw">' + br(64) + br(44) + '</div></div></div>',
      vi('My team') + kr('<span class="gd-dm x4">Paste league link or ID</span>', 'padding:3cqw') + po('Connect', 'f', 'margin-top:2.600cqw;width:100%'),
      vi('My team') + kr('<span>espn.com/hockey/league?leagueId=1204…</span>', 'padding:3cqw;border-color:var(--d-c)') + po('Connect', 'f x2', 'margin-top:2.600cqw;width:100%'),
      vi('Which team is yours?') + galds(kv('y', 'Magnus’s Magnificent', '') + kv('r', 'Janis’s Scary Team', '', 'x3') + kv('b', 'Kalvis’s Top-Notch', '')),
      '<div style="text-align:center"><b class="gd-pl" style="font-size:11cqw;line-height:1">✓</b><div style="font-size:4.400cqw;margin-top:1.400cqw">Your team is ready</div><small>roster · scoring · opponent</small></div>'],
      [[0, 'x1', 0, 'Copy the address of your ESPN league'], [0, 'x1', 1, 'Copy the address of your ESPN league'], [1, 'x4', 1, 'Paste it here'], [2, 'x2', 1, 'Press Connect'], [3, 'x3', 0, 'Tap your team'], [3, 'x3', 1, 'Tap your team'], [4, '', 0, 'Everything else loads by itself']]],
    han: ['Add a team by hand', [
      vi('Add your players') + kr('<span class="gd-dm x1">Type a name or a team</span>', 'padding:3cqw'),
      vi('Add your players') + kr('mcdav<span style="color:var(--d-c)">|</span>', 'padding:3cqw;border-color:var(--d-c)') + '<div style="margin-top:1.600cqw">' + galds(li('y', 'Connor McDavid', '<small>EDM · C</small>', 'x2')) + '</div>',
      vi('Your players') + galds(li('y', 'Connor McDavid', '<b class="gd-pl">✓</b>') + li('g', 'Cale Makar', '<b class="gd-pl">✓</b>') + li('r', 'Jack Hughes', '<b class="gd-pl">✓</b>'))],
      [[0, 'x1', 1, 'Type a player’s name'], [1, 'x2', 0, 'Tap him in the list'], [1, 'x2', 1, 'Tap him in the list'], [2, '', 0, 'Do the same for the whole team'], [2, '', 0, 'Or paste your whole team page at once']]],
    dar: ['Do a task', [
      '<span class="gd-ls" style="color:#fbbf24">● BEFORE PUCK</span>' + kr(rw('<span class="gd-tx">Add McAvoy, drop Cozens<br><small>+4.9 projected points</small></span>' + po('Open ›', 'x1'), 'padding:2.800cqw'), 'margin-top:1.600cqw'),
      vi('Pickups') + galds(li('y', 'McAvoy', '<b class="gd-pl">+4.9</b>', 'on') + '<div class="gd-ls gd-dm" style="padding:2.200cqw 2.400cqw 1cqw">WHO GOES</div>' + li('r', 'Cozens', '', 'w')),
      '<div style="text-align:center;font-size:4.200cqw">Make this move in ESPN</div>' + kr(rw(av('y') + '<span class="gd-tx">Add McAvoy</span><b class="gd-pl">✓</b>', 'padding:2.200cqw 2.600cqw') + rw(av('r') + '<span class="gd-tx">Drop Cozens</span><b class="gd-pl">✓</b>', 'padding:2.200cqw 2.600cqw;border-top:1px solid var(--gl)'), 'margin-top:2.400cqw'),
      '<div style="text-align:center"><b class="gd-pl" style="font-size:11cqw;line-height:1">✓</b><div style="font-size:4.400cqw;margin-top:1.400cqw">The task is gone</div><small>after 2 minutes, or press Refresh</small></div>'],
      [[0, 'x1', 0, 'Press Open ›'], [0, 'x1', 1, 'Press Open ›'], [1, '', 0, 'The move is already picked'], [2, '', 0, 'Make it in ESPN'], [3, '', 0, 'The task disappears by itself']]],
    pas: ['Hide a task', [
      '<span class="gd-ls" style="color:var(--d-c)">● THIS WEEK</span>' + kr(rw('<span class="gd-tx">Best move: add Hutson</span>' + po('Open ›') + '<span class="gd-dm x1" style="font-size:4.400cqw">×</span>', 'padding:2.800cqw'), 'margin-top:1.600cqw'),
      '<span class="gd-ls" style="color:var(--d-c)">● THIS WEEK</span>' + kr(rw('<span class="gd-tx gd-dm">Hidden until next week</span><b class="x2" style="color:var(--d-c)">Undo</b>', 'padding:3.400cqw 2.800cqw'), 'margin-top:1.600cqw')],
      [[0, 'x1', 0, 'Tap × on the right'], [0, 'x1', 1, 'Tap × on the right'], [1, '', 0, 'It is hidden'], [1, 'x2', 0, 'Undo brings it back']]],
    nak: ['See last night', [
      kr('<div style="padding:2.600cqw 2.800cqw">' + rw(br(44) + '<b style="font-size:3cqw;color:var(--d-c)">Win 20%</b>', 'justify-content:space-between') + '<b style="display:block;margin-top:1.800cqw;font-size:5.400cqw">75.6 – 88.0</b></div><div class="gd-rw x1" style="justify-content:space-between;padding:2.200cqw 2.800cqw;border-top:1px solid var(--gl);background:var(--gp)"><span><small>LAST NIGHT</small><br><b style="font-size:4.200cqw">12.2 – 45.2</b></span><span style="text-align:right"><b style="color:var(--go)">10.7 pts</b><br><small>left on your bench</small></span></div>', 'overflow:hidden;margin-top:3cqw'),
      vi('Last night') + galds(li('r', 'Larkin', '<b>4.0</b>') + li('b', 'Nylander', '<b>2.0</b>') + '<div class="gd-ls gd-dm" style="padding:2cqw 2.400cqw .8cqw">ON YOUR BENCH</div>' + li('v', 'Dorofeyev', '<b class="x2" style="color:var(--go)">4.2</b>'))],
      [[0, '', 0, 'In the morning the card shows last night'], [0, 'x1', 1, 'Tap it'], [1, '', 0, 'Every player and his points'], [1, 'x2', 0, 'Orange – your lineup had room for him']]],
    sas: ['Fix your lineup', [
      vi('Roster') + galds(li('y', 'Jack Hughes', ch('s x1', 'BN') + ch('c', '@NYR'), 'w') + li('r', 'McDavid', ch('p', 'F') + '<span class="gd-dm">no game</span>')),
      '<div style="text-align:center;font-size:4.200cqw;margin-bottom:2.400cqw">In ESPN: swap them</div>' + galds(li('y', 'Jack Hughes', ch('z', 'F')) + li('r', 'McDavid', ch('p', 'BN'))),
      rw('<span class="gd-tx" style="font-size:4.400cqw;font-weight:700">My team</span>' + '<span class="gd-ib x2">' + ik('at') + '</span>', 'margin-bottom:2cqw') + galds(li('y', 'Jack Hughes', ch('s', 'BN') + ch('c', '@NYR'), 'w') + li('r', 'McDavid', ch('p', 'F') + '<span class="gd-dm">no game</span>')),
      vi('Roster') + galds(li('y', 'Jack Hughes', ch('p', 'F') + ch('c', '@NYR')) + li('r', 'McDavid', ch('p', 'BN') + '<span class="gd-dm">no game</span>'))],
      [[0, 'x1', 0, 'Highlighted – plays tonight, but on your bench'], [0, 'x1', 0, 'Highlighted – plays tonight, but on your bench'], [1, '', 0, 'Swap them in ESPN'], [2, 'x2', 1, 'Press Refresh'], [3, '', 0, 'Now he plays for you']]],
    lig: ['Switch league', [
      lg('var(--d-c)', 'Points league', 'this week 7.7 – 2.6'),
      lg('var(--d-c)', 'Points league', 'this week 7.7 – 2.6') + '<div style="margin-top:1.600cqw">' + galds(kv('b', 'Points league', '<b class="gd-pl">✓</b>') + kv('v', 'Category league', '', 'x2')) + '</div>',
      lg('var(--d-v)', 'Category league', 'this week 3-3-4') + kr('<div style="text-align:center">' + '<b style="font-size:6cqw">4.7 – 5.3</b><br><small>its matchup, tasks and roster</small></div>', 'margin-top:2cqw;padding:2.600cqw')],
      [[0, '*', 0, 'Tap the league card at the top'], [0, '*', 1, 'Tap the league card at the top'], [1, 'x2', 0, 'Pick another league'], [1, 'x2', 1, 'Pick another league'], [2, '', 0, 'Every page now shows this league']]],
    try1: ['Try a player', [
      galds('<div class="gd-dm" style="padding:2.200cqw 2.400cqw;font-size:2.600cqw">Free agents</div>' + li('y', 'McAvoy', '<b class="gd-pl">+4.9</b>', 'x1') + li('r', 'L. Hutson', '<b class="gd-pl">+4.2</b>') + li('g', 'Hofer', '<b class="gd-pl">+3.6</b>')).replace('gd-li:first-child', 'gd-li'),
      kr(rw(av('y') + '<span class="gd-tx" style="font-size:3.800cqw">McAvoy</span><b class="gd-pl" style="font-size:6.400cqw">+4.9</b>') + '<div class="gd-ls gd-dm" style="margin:2.200cqw 0 1.300cqw">WHO GOES</div><div class="gd-rw" style="height:9.600cqw;padding:0 2cqw;border:1px solid rgba(251,133,133,.6);background:rgba(251,133,133,.12);border-radius:2cqw">' + av('r', 6) + '<span class="gd-tx">Cozens</span><b class="gd-pl">+4.9</b></div>' + po('Try in my lineup', 'f x2', 'width:100%;margin-top:2.600cqw'), 'padding:3cqw'),
      vi('My team') + tj('<span class="gd-tx">McAvoy for Cozens</span><b class="gd-pl">+4.9</b><span class="x3" style="margin-left:1.500cqw">×</span>') + VS(94.3, 76.2, 83, 76)],
      [[0, 'x1', 0, 'Tap a free agent'], [0, 'x1', 1, 'Tap a free agent'], [1, 'x2', 0, 'See who goes for him'], [1, 'x2', 1, 'Press Try in my lineup'], [2, '', 0, 'This is your week with him'], [2, 'x3', 0, '× brings your real team back']]],
    all1: ['Use all your adds', [
      kr('<div style="font-size:3.600cqw">Best 2 moves together</div><b class="gd-pl" style="font-size:7cqw">+7.3</b><div class="gd-rw" style="margin-top:2cqw">' + av('y') + '<span>McAvoy<br><small>for Cozens</small></span><span style="width:1.500cqw"></span>' + av('b') + '<span>Hofer<br><small>for Murashov</small></span></div>' + po('Try all', 'x1', 'margin-top:3cqw;width:100%'), 'padding:3cqw;border-color:rgba(52,211,153,.4);background:color-mix(in srgb,var(--d-c) 9%,var(--gc))'),
      vi('My team') + tj(ch('c', 'McAvoy for Cozens') + ch('c', 'Hofer for Murashov')) + VS(96.7, 76.2, 86, 76)],
      [[0, 'x1', 0, 'The best set for the adds you have left'], [0, 'x1', 1, 'Press Try all'], [1, '', 0, 'Both moves are in your week'], [1, '', 0, 'Like it? Make them in ESPN']]],
    goa1: ['Check tonight’s goalies', [
      sg(['All', 'F', 'D', '#x1Goalies'], 0) + '<div style="margin-top:2.600cqw">' + galds(li('y', 'McAvoy', '<b class="gd-pl">+4.9</b>') + li('r', 'L. Hutson', '<b class="gd-pl">+4.2</b>') + li('g', 'Coyle', '<b class="gd-pl">+3.6</b>')) + '</div>',
      sg(['All', 'F', 'D', 'Goalies'], 3) + '<div style="margin-top:2.600cqw">' + galds(li('b', 'Hofer', ch('o', '98%')) + li('g', 'Greaves', ch('o', '97%'), 'x2') + li('r', 'Allen', ch('p', '33%'))) + '</div>',
      sg(['All', 'F', 'D', 'Goalies'], 3) + '<div style="margin-top:2.600cqw">' + galds(li('b', 'Hofer', ch('z', '✓')) + li('g', 'Greaves', ch('z', '✓'), 'x3') + li('r', 'Allen', ch('p', '0%'))) + '</div>'],
      [[0, 'x1', 0, 'Tap Goalies'], [0, 'x1', 1, 'Tap Goalies'], [1, 'x2', 0, '% – his chance to start tonight'], [1, 'x2', 0, '% – his chance to start tonight'], [2, 'x3', 0, '✓ – the team confirmed him'], [2, 'x3', 0, '✓ – the team confirmed him']]],
    pie: ['Take a ready offer', [
      '<div style="font-size:3.800cqw;margin-bottom:2cqw">Offers for you</div>' + galds(li('r', 'Draisaitl<br><small>for Boldy + Larkin</small>', '<b class="gd-pl">+44</b>', 'x1') + li('g', 'Robertson<br><small>for Cozens + Josi</small>', '<b class="gd-pl">+31</b>')),
      '<b class="gd-pl" style="font-size:5cqw">Both teams win</b><div style="position:relative;height:1.900cqw;margin:6cqw 0 5.400cqw;border-radius:2cqw;background:linear-gradient(90deg,rgba(248,113,113,.5),var(--gp) 45% 55%,rgba(52,211,153,.55))"><i style="position:absolute;left:62%;top:-1cqw;width:3.900cqw;height:3.900cqw;border-radius:50%;background:var(--d-v)"></i><i style="position:absolute;left:80%;top:-1cqw;width:3.900cqw;height:3.900cqw;border-radius:50%;background:var(--d-c)"></i><b style="position:absolute;left:74%;top:-5cqw;font-size:2.700cqw">You +44</b><b style="position:absolute;left:54%;top:3.400cqw;font-size:2.700cqw">Them +11</b></div>' + po('Copy offer', 'f x2', 'width:100%')],
      [[0, 'x1', 0, 'Tap an offer you like'], [0, 'x1', 1, 'Tap an offer you like'], [1, '', 0, 'Dots on the right – both teams gain'], [1, 'x2', 0, 'Copy it and send it'], [1, 'x2', 1, 'Copy it and send it']]],
    pas2: ['Check your own trade', [
      '<div style="display:grid;grid-template-columns:1fr 1fr;gap:2cqw"><div><div class="gd-ls gd-mi" style="margin-bottom:1.400cqw">YOU GIVE</div>' + galds(li('g', 'Boldy', '109', 'x1') + li('r', 'Nylander', '86')) + '</div><div><div class="gd-ls gd-pl" style="margin-bottom:1.400cqw">YOU GET</div>' + galds(li('y', 'Josi', '117', 'x2') + li('b', 'Suzuki', '111')) + '</div></div>',
      '<div style="display:grid;grid-template-columns:1fr 1fr;gap:2cqw"><div><div class="gd-ls gd-mi" style="margin-bottom:1.400cqw">YOU GIVE</div>' + galds(li('g', 'Boldy', '<b class="gd-mi">✓</b>', 'w') + li('r', 'Nylander', '86')) + '</div><div><div class="gd-ls gd-pl" style="margin-bottom:1.400cqw">YOU GET</div>' + galds(li('y', 'Josi', '117', 'x2') + li('b', 'Suzuki', '111')) + '</div></div>',
      '<b class="gd-pl" style="font-size:5cqw">You win</b><div class="gd-dm" style="margin:.6cqw 0 2.400cqw;font-size:2.900cqw">+8 for the rest of the season</div>' + kr(['This week|81.7|82.9', 'Dec 28|141.0|143.6', 'Jan 4|142.8|146.1'].map(function (x, i) { x = x.split('|'); return rw('<span class="gd-tx gd-dm">' + x[0] + '</span><span>' + x[1] + '</span><span class="gd-dm">→</span><b class="gd-pl">' + x[2] + '</b>', 'padding:1.900cqw 2.600cqw;' + (i ? 'border-top:1px solid var(--gl)' : '')); }).join(''))],
      [[0, 'x1', 0, 'Tap a player you give'], [0, 'x1', 1, 'Tap a player you give'], [1, 'x2', 0, 'Tap a player you get'], [1, 'x2', 1, 'Tap a player you get'], [2, '', 0, 'See who wins'], [2, '', 0, 'And your points week by week']]],
    die: ['Find teams for two days', (function () {
      var K = 'flex:1;min-width:0;text-align:center', gal = function (a, b) { return '<div class="gd-rw" style="gap:1.600cqw;margin-bottom:2.200cqw"><span style="width:12cqw"></span>' + [['Tue', '11', 0], ['Thu', '4', 0], ['Sat', '11', a, 'x1'], ['Sun', '7', b, 'x2']].map(function (x) { return '<span class="gd-kr ' + (x[3] || '') + '" style="' + K + ';padding:1.500cqw 0;border-radius:2cqw;' + (x[2] ? 'border-color:var(--d-c);background:color-mix(in srgb,var(--d-c) 18%,var(--gc))' : '') + '"><small>' + x[0] + '</small><br><b>' + x[1] + '</b></span>'; }).join('') + '</div>'; };
      var RI = { CBJ: ['@MTL', '', 'WSH', 'EDM'], TOR: ['', 'OTT', '@MTL', ''], MTL: ['CBJ', '', 'TOR', '@DAL'], COL: ['UTA', '', '', 'ANA'] }, r = function (L, a, b) { return galds(L.map(function (n) { return '<div class="gd-rw gd-li" style="gap:1.600cqw;padding:0;height:8.400cqw"><b style="width:12cqw;padding-left:2.400cqw">' + n + '</b>' + RI[n].map(function (x, i) { return '<span style="' + K + '">' + (x ? ch((i === 2 && a) || (i === 3 && b) ? 'c' : 'p', x, 'min-width:10.500cqw') : '') + '</span>'; }).join('') + '</div>'; }).join('')); };
      return [gal(0, 0) + r(['CBJ', 'TOR', 'MTL', 'COL']), gal(1, 0) + r(['CBJ', 'TOR', 'MTL'], 1), gal(1, 1) + r(['CBJ', 'MTL'], 1, 1)];
    })(), [[0, 'x1', 0, 'Tap a day'], [0, 'x1', 1, 'Tap a day'], [1, 'x2', 0, 'Tap one more'], [1, 'x2', 1, 'Tap one more'], [2, '', 0, 'These teams play on both days'], [2, '', 0, 'Their free agents give you 2 games']]],
    vsk: ['See easy games for goalies', (function () {
      var r = function (k) { return '<div style="margin-top:2.600cqw">' + galds([['CBJ', '@MTL', 'WSH', 'EDM'], ['BOS', 'OTT', '', '@BUF'], ['COL', 'UTA', '@CHI', 'ANA']].map(function (x, j) { return '<div class="gd-rw gd-li" style="gap:1.600cqw;height:9.600cqw"><b style="width:12cqw">' + x[0] + '</b>' + x.slice(1).map(function (y, i) { return '<span style="flex:1;text-align:center">' + (y ? ch(k[j * 3 + i], y, 'width:100%') : '') + '</span>'; }).join('') + '</div>'; }).join('')) + '</div>'; };
      return [sg(['For skaters', '#x1For goalies'], 0) + r(['z', 'p', 's', 'p', '', 'z', 'p', 's', 'z']), sg(['For skaters', 'For goalies'], 1) + r(['p', 's', 's', 'z', '', 'p', 'z', 'z', 'p'])];
    })(), [[0, '', 0, 'Green – easy games for your skaters'], [0, 'x1', 0, 'Tap For goalies'], [0, 'x1', 1, 'Tap For goalies'], [1, '', 0, 'Now green is easy for your goalies'], [1, '', 0, 'Now green is easy for your goalies']]],
    kar: ['Open any player', [
      vi('Any page') + galds(li('r', '<span class="x1" style="border-bottom:.4cqw solid var(--d-c)">Slafkovský</span>', '<b>7.0</b>') + li('y', 'Hughes', '<b>7.7</b>') + li('g', 'Makar', '<b>2.6</b>')),
      kr(rw(av('r', 13) + '<span class="gd-tx"><b style="font-size:4cqw">Slafkovský</b><br><b style="font-size:8cqw;line-height:1.200">3.68</b> <b class="gd-pl">▲ 89%</b><br><small>FP/G · last 14 days</small></span>') + '<div style="display:flex;align-items:flex-end;gap:1cqw;height:12cqw;margin-top:2.400cqw">' + [20, 58, 28, 70, 84, 42, 96, 60].map(function (h) { return '<i style="flex:1;height:' + h + '%;border-radius:.8cqw .8cqw 0 0;background:var(--d-c);' + (h < 36 ? 'opacity:.4' : '') + '"></i>'; }).join('') + '</div>', 'padding:3cqw')],
      [[0, 'x1', 0, 'Tap a name on any page'], [0, 'x1', 1, 'Tap a name on any page'], [1, '', 0, 'His card opens on top'], [1, '', 0, 'His card opens on top']]],
    mek: ['Find a player or a team', [
      kr('<span class="gd-dm x1">Search any player…</span>', 'padding:3cqw'),
      kr('rangers<span style="color:var(--d-c)">|</span>', 'padding:3cqw;border-color:var(--d-c)') + '<div style="margin-top:1.600cqw">' + galds(li('b', 'Lafrenière', '<small>NYR · LW</small>') + li('r', 'Zibanejad', '<small>NYR · C</small>', 'x2') + li('g', 'Fox', '<small>NYR · D</small>')) + '</div>',
      kr(rw(av('r', 13) + '<span class="gd-tx"><b style="font-size:4cqw">Zibanejad</b><br><b style="font-size:8cqw;line-height:1.200">2.41</b> <b class="gd-pl">▲ 12%</b><br><small>FP/G · last 14 days</small></span>'), 'padding:3cqw')],
      [[0, 'x1', 1, 'Type a name or a team'], [1, '', 0, 'A team shows its whole roster'], [1, 'x2', 0, 'Tap a player'], [1, 'x2', 1, 'Tap a player'], [2, '', 0, 'Here is his card']]],
    lab: ['Sell a lucky player', [
      '<div class="gd-ls" style="color:var(--go);margin-bottom:1.600cqw">SELL HIGH</div>' + galds(li('y', 'McDavid<br><small>26 goals · 15 expected</small>', '<b style="color:var(--go)">+11</b>') + '<div style="padding:0 2.400cqw 2.400cqw">' + po('Find offers', 'x1', 'width:100%') + '</div>'),
      '<div style="font-size:3.800cqw;margin-bottom:2cqw">What you can get for him</div>' + galds(li('r', 'Celebrini + Josi', '<b class="gd-pl">+38</b>') + li('b', 'Robertson + Suzuki', '<b class="gd-pl">+29</b>'))],
      [[0, '', 0, 'More goals than his chances are worth'], [0, 'x1', 0, 'Press Find offers'], [0, 'x1', 1, 'Press Find offers'], [1, '', 0, 'Offers just for him']]],
    pir: ['Get an unlucky player', [
      '<div class="gd-ls" style="color:var(--gv);margin-bottom:1.600cqw">FREE IN YOUR LEAGUE</div>' + galds(li('g', 'Coyle<br><small>6 goals · 9 expected</small>', po('Add', 'x1')) + li('b', 'Rossi<br><small>7 goals · 9 expected</small>', po('Add'))),
      vi('Pickups') + galds(li('g', 'Coyle', '<b class="gd-pl">+2.8</b>', 'on') + '<div class="gd-ls gd-dm" style="padding:2.200cqw 2.400cqw 1cqw">WHO GOES</div>' + li('r', 'Cozens', '', 'w'))],
      [[0, '', 0, 'Nobody has them, and the goals should come'], [0, 'x1', 0, 'Press Add'], [0, 'x1', 1, 'Press Add'], [1, '', 0, 'Pickups shows who to drop for him']]]
  };
  var KURAS = { st: ['con', 'han'], ov: ['dar', 'nak', 'pas'], mt: ['sas', 'lig'], pk: ['try1', 'all1', 'goa1'], tr: ['pie', 'pas2'], bs: ['lab', 'pir'], sc: ['die', 'vsk'], fc: ['kar', 'mek'] };
  var KUR = '<div class="gd-ku"><svg viewBox="0 0 24 24"><path d="M5 2.500l14.500 9.300-6.500 1.300 3.700 6.900-3 1.600-3.700-7L5 19.200z" fill="#fff" stroke="#04122b" stroke-width="1.400" stroke-linejoin="round"/></svg></div>';
  function aina(id) { var a = AIN[id]; return '<figure data-ai="' + id + '"><div class="gd-b gd-l" role="button" tabindex="0" aria-label="' + a[0] + ' – pause or play">' + a[1].map(function (x, i) { return '<div class="gd-sl' + (i ? '' : ' on') + '"><div>' + x + '</div></div>'; }).join('') + KUR + '<span class="gd-pz"><svg viewBox="0 0 24 24"><path d="M7 4l13 8-13 8z"/></svg></span></div><div class="gd-pr">' + a[2].map(function () { return '<i></i>'; }).join('') + '</div><figcaption><b>' + a[0] + '</b><span></span></figcaption></figure>'; }
  function merogs(f) {                                    // saturs aizņem skatuvi: mērogs vienāds visiem darbības kadriem
    var b = f.querySelector('.gd-l'), L = f.querySelectorAll('.gd-sl > div'), H = b.clientHeight * .9, m = 1, i, h; if (!H) return;
    for (i = 0; i < 4; i++) { b.style.setProperty('--m', m.toFixed(3)); h = 0; L.forEach(function (x) { h = Math.max(h, x.offsetHeight); }); if (!i) m = Math.max(1, Math.min(1.360, H / h)); else if (h * m > H) m = Math.max(.8, Math.min(m * .96, H / h)); else break; }
  }
  function kadrs(f, n) {
    var a = AIN[f.getAttribute('data-ai')], k = a[2][n], b = f.querySelector('.gd-b'), L = f.querySelectorAll('.gd-sl'), ku = f.querySelector('.gd-ku'), t, r, q; f.__n = n;
    L.forEach(function (x, i) { x.classList.toggle('on', i === k[0]); }); f.querySelectorAll('.gd-pr i').forEach(function (x, i) { x.classList.toggle('on', i <= n); }); f.querySelector('figcaption span').textContent = k[3];
    f.querySelectorAll('.gd-hv').forEach(function (x) { x.classList.remove('gd-hv'); });
    t = k[1] === '*' ? L[k[0]].querySelector('.gd-kr') : (k[1] ? L[k[0]].querySelector('.' + k[1]) : null);
    if (t) { r = t.getBoundingClientRect(); q = b.getBoundingClientRect(); if (r.width) { ku.style.transform = 'translate(' + Math.round(r.left - q.left + Math.min(r.width * .55, r.width - 6)) + 'px,' + Math.round(r.top - q.top + r.height * .55) + 'px)'; ku.style.opacity = 1; } if (t.classList.contains('gd-li')) t.classList.add('gd-hv'); } else ku.style.opacity = 0;
    ku.classList.remove('kl'); if (k[2] && t) { void ku.offsetWidth; ku.classList.add('kl'); }
  }
  function solis() { T.forEach(function (f) { if (f.__red && !f.classList.contains('st') && f.isConnected && !d.hidden) kadrs(f, ((f.__n === undefined ? -1 : f.__n) + 1) % AIN[f.getAttribute('data-ai')][2].length); }); }

  // ---------------- saturs ----------------
  function sad(k) { for (var i = 0; i < D.s.length; i++) if (D.s[i][0] === k) return D.s[i]; return null; }
  function ac(id, nos, maz, sat) { return '<div class="gd-ac' + (S.at[id] ? ' at' : '') + '"><button type="button" data-a="ac:' + id + '" aria-expanded="' + !!S.at[id] + '"><span>' + nos + '<small>' + maz + '</small></span>' + ik('up') + '</button><div>' + sat + '</div></div>'; }
  function soli(k) { var n = 0; return D.o[k].map(function (gr) { n = 0; return (gr[0] ? '<h4>' + esc(gr[0]) + '</h4>' : '') + '<ol class="gd-so">' + gr[1].map(function (x) { n++; return '<li><span class="gd-nr">' + n + '</span><span><b>' + esc(x[0]) + '</b> ' + esc(x[1]) + '</span></li>'; }).join('') + '</ol>'; }).join(''); }
  function jaut(L) { return L.map(function (x) { var i = D.q.indexOf(x), id = 'q' + i; return '<div class="gd-q' + (S.at[id] ? ' at' : '') + '" data-qi="' + i + '"><button type="button" data-a="ac:' + id + '" aria-expanded="' + !!S.at[id] + '"><span>' + esc(x[1]) + '</span>' + ik('up') + '</button><p>' + esc(x[2]) + '</p></div>'; }).join(''); }
  function zimes(L) { return '<div class="gd-zl">' + L.map(function (x) { return '<div class="gd-z"><span>' + (x[1].charAt(0) === '~' ? '<i class="gd-zi">' + ik(x[1].slice(1)) + '</i>' : x[1]) + '</span><span>' + esc(x[2]) + '</span></div>'; }).join('') + '</div>'; }
  function grupas(L) { var o = []; L.forEach(function (x) { if (o.indexOf(x[0]) < 0) o.push(x[0]); }); return o; }
  function karte(k) {
    var L = D.d[k];
    return '<div class="gd-k"><div class="gd-b" data-bi="' + k + '"><div class="gd-in">' + bilde(k) + '</div></div><div class="gd-kl">' + L.map(function (x, i) { return '<button type="button" data-n="' + i + '"><span class="gd-nr">' + (i + 1) + '</span><span><b>' + esc(x[0]) + '</b><small>' + esc(x[1]) + '</small></span></button>'; }).join('') + '</div></div>';
  }
  function sadala() {
    var k = S.s, x = sad(k), h, q, z, n;
    h = '<div class="gd-h"><span class="gd-hi">' + ik(k) + '</span><div><h3>' + esc(x[1]) + (D.p && 'st mt tr fc'.indexOf(k) >= 0 ? '<span class="gd-pro">Pro</span>' : '') + '</h3><p>' + esc(x[2]) + '</p></div>' + (x[3] ? '<a class="nav-a gd-go" data-nav="u:' + x[3] + '" href="' + esc(x[4]) + '" target="_blank" rel="noopener">' + (k === 'st' ? 'Go to My team' : 'Open page') + ' ›</a>' : '') + '</div>';
    if (k === 'zi') return h + grupas(D.z).map(function (gr, i) { return '<span class="gd-gl"' + (i ? '' : ' style="margin-top:6px"') + '>' + esc(gr) + '</span>' + zimes(D.z.filter(function (y) { return y[0] === gr; })); }).join('');
    if (k === 'va') return h + D.v.map(function (gr, i) { return '<span class="gd-gl"' + (i ? '' : ' style="margin-top:6px"') + '>' + esc(gr[0]) + '</span><div class="gd-va">' + gr[1].map(function (y) { return '<div><b>' + esc(y[0]) + '</b><span>' + esc(y[1]) + '</span></div>'; }).join('') + '</div>'; }).join('');
    if (k === 'qu') return h + grupas(D.q).map(function (gr, i) { return '<h4 class="gd-vg"' + (i ? '' : ' style="margin-top:0!important"') + '>' + esc(gr) + '</h4>' + jaut(D.q.filter(function (y) { return y[0] === gr; })); }).join('');
    q = D.q.filter(function (y) { return y[3].indexOf(k) >= 0; }); z = D.z.filter(function (y) { return y[3].indexOf(k) >= 0; }); n = D.o[k].reduce(function (a, y) { return a + y[1].length; }, 0);
    return h + karte(k) + '<span class="gd-gl">How to</span><div class="gd-da">' + KURAS[k].map(aina).join('') + '</div>' + (z.length ? '<span class="gd-gl">Signs on this page</span>' + zimes(z) : '')
      + '<span class="gd-gl">Want all the details?</span>' + ac('o' + k, 'Step by step', n + ' steps', soli(k)) + (q.length ? ac('j' + k, 'Questions', q.length + (q.length === 1 ? ' answer' : ' answers'), jaut(q)) : '');
  }
  function iezime(t, V2) { var h = esc(t); V2.forEach(function (v) { var i = norm(t).indexOf(v); if (i >= 0 && norm(t).length === t.length && h === t) h = t.slice(0, i) + '\u0001' + t.slice(i, i + v.length) + '\u0002' + t.slice(i + v.length); }); return esc(h).replace('\u0001', '<mark>').replace('\u0002', '</mark>').replace(/&amp;(amp|lt|gt|quot);/g, '&$1;'); }
  function mekle() {
    var V2 = norm(S.q).split(/\s+/).filter(Boolean), o = [];
    function sk(t, a) { var x = norm(t), y = norm(a), s = 0; for (var i = 0; i < V2.length; i++) { if (x.indexOf(V2[i]) >= 0) s += x.indexOf(V2[i]) === 0 ? 5 : 3; else if (y.indexOf(V2[i]) >= 0) s += 1; else return 0; } return s; }
    D.s.forEach(function (x) { var s = sk(x[1], x[2]); if (s) o.push([s + 3, x[0], x[1], x[2], '', '']); });
    D.q.forEach(function (x, i) { var s = sk(x[1], x[2]); if (s) o.push([s + 1, 'qu', x[1], x[2], 'q' + i, 'Questions']); });
    Object.keys(D.d).forEach(function (k) { D.d[k].forEach(function (x) { var s = sk(x[0], x[1]); if (s) o.push([s, k, x[0], x[1], '', sad(k)[1]]); }); });
    Object.keys(D.o).forEach(function (k) { D.o[k].forEach(function (gr) { gr[1].forEach(function (x) { var s = sk(x[0], x[1]); if (s) o.push([s, k, x[0], x[1], 'o' + k, sad(k)[1] + ' – step by step']); }); }); });
    D.v.forEach(function (gr) { gr[1].forEach(function (x) { var s = sk(x[0], x[1]); if (s) o.push([s + (norm(x[0]) === norm(S.q).trim() ? 6 : 0), 'va', x[0], x[1], '', 'Words']); }); });
    D.z.forEach(function (x) { var t = x[1].replace(/<[^>]+>/g, '').replace(/^~.*/, ''), s = sk(t, x[2]); if (s) o.push([s, 'zi', t || x[2], t ? x[2] : '', '', 'Symbols']); });
    o.sort(function (a, b) { return b[0] - a[0]; });
    return o.length ? '<div class="gd-re">' + o.slice(0, 24).map(function (x) { return '<button type="button" data-a="re:' + x[1] + ':' + x[4] + '"><span class="gd-hi">' + ik(x[1]) + '</span><span><b>' + iezime(x[2], V2) + '</b>' + (x[3] ? '<small>' + iezime(x[3], V2) + '</small>' : '') + '</span><em>' + esc(x[5]) + '</em></button>'; }).join('') + '</div>' : '<div class="gd-tk">Nothing found. Try one word, for example <b>waivers</b>, <b>goalie</b> or <b>B2B</b>.</div>';
  }
  function zimet(tikai) {
    var v = d.querySelector('.gd-vieta'), h; if (!v || !D) return; R = v.querySelector(':scope > .gd');
    if (!R) { R = d.createElement('div'); R.className = 'gd'; R.innerHTML = '<nav class="gd-m" aria-label="Guide"></nav><div class="gd-s"><label class="gd-me">' + ik('me') + '<input type="search" placeholder="Search the guide" autocomplete="off" autocapitalize="off" spellcheck="false" enterkeyhint="search" aria-label="Search the guide"></label><div class="gd-c"></div></div>'; v.appendChild(R);
      R.addEventListener('click', klik); R.addEventListener('keydown', function (e) { if ((e.key === 'Enter' || e.key === ' ') && e.target.matches('.gd-l')) { e.preventDefault(); e.target.click(); } }); R.addEventListener('mouseover', virs); R.addEventListener('mouseout', nost); R.querySelector('input').addEventListener('input', function (e) { S.q = e.target.value; saturs(); }); R.querySelector('input').addEventListener('keydown', function (e) { if (e.key === 'Escape' && S.q) { S.q = ''; e.target.value = ''; saturs(); } else if (e.key === 'Enter') { var b = R.querySelector('.gd-re button'); if (b) b.click(); } }); }
    h = D.s.map(function (x) { return (x[0] === 'zi' ? '<hr>' : '') + '<button type="button" data-a="s:' + x[0] + '" aria-pressed="' + (x[0] === S.s && !S.q.trim()) + '">' + ik(x[0]) + esc(x[1]) + '</button>'; }).join('');
    R.querySelector('.gd-m').innerHTML = h; if (R.querySelector('input').value !== S.q) R.querySelector('input').value = S.q; saturs(); v.classList.add('gat');
    var p = R.querySelector('.gd-m [aria-pressed="true"]'), m = R.querySelector('.gd-m'); if (p && m.scrollWidth > m.clientWidth) m.scrollLeft = p.offsetLeft - 60;
  }
  function saturs() {
    var c = R.querySelector('.gd-c'), q = S.q.trim(); T = []; if (io) io.disconnect();
    c.innerHTML = q ? mekle() : sadala(); R.querySelectorAll('.gd-m button').forEach(function (b) { b.setAttribute('aria-pressed', !q && b.getAttribute('data-a') === 's:' + S.s); });
    c.querySelectorAll('.gd-b[data-bi]').forEach(numuri);
    T = Array.prototype.slice.call(c.querySelectorAll('figure[data-ai]')); io = new w.IntersectionObserver(function (E) { E.forEach(function (x) { var bija = x.target.__red; x.target.__red = x.isIntersecting; if (x.isIntersecting && !bija && x.target.__n === undefined) kadrs(x.target, 0); }); }, { threshold: .35 }); T.forEach(function (f) { merogs(f); io.observe(f); });
    try { w.sessionStorage.setItem('nhl_gd', S.s); } catch (e) {}
  }
  function numuri(b) {                                    // numuri un rāmji – no bildes daļu īstajām vietām
    var q = b.getBoundingClientRect(), o = {}; if (!q.width) return;
    b.querySelectorAll('[data-g]').forEach(function (e) { var i = e.getAttribute('data-g'), r = e.getBoundingClientRect(), z = o[i]; if (!z) o[i] = { l: r.left, t: r.top, r: r.right, b: r.bottom, p: e.getAttribute('data-gr') }; else { z.l = Math.min(z.l, r.left); z.t = Math.min(z.t, r.top); z.r = Math.max(z.r, r.right); z.b = Math.max(z.b, r.bottom); } });
    Object.keys(o).forEach(function (i) {
      var z = o[i], p = .9, L = (z.l - q.left) / q.width * 100 - p, A = (z.t - q.top) / q.height * 100 - p * 1.500, W = (z.r - z.l) / q.width * 100 + 2 * p, H = (z.b - z.t) / q.height * 100 + 3 * p, v = d.createElement('div'), n = d.createElement('button');
      v.className = 'gd-vt'; v.setAttribute('data-n', i); v.style.cssText = 'left:' + L + '%;top:' + A + '%;width:' + W + '%;height:' + H + '%'; n.type = 'button'; n.className = 'gd-dz'; n.setAttribute('data-n', i); n.setAttribute('aria-label', D.d[b.getAttribute('data-bi')][i][0]); n.textContent = +i + 1;
      n.style.cssText = 'left:clamp(2.700cqw,' + (z.p ? L + W + .9 : L - .9) + '%,97.300cqw);top:clamp(2.700cqw,' + A + '%,95%)'; b.appendChild(v); b.appendChild(n);
    });
  }
  function rada(k, n) { k.querySelectorAll('.gd-vt').forEach(function (x) { x.classList.toggle('on', x.getAttribute('data-n') === n); }); k.querySelectorAll('.gd-kl button').forEach(function (x) { x.classList.toggle('on', x.getAttribute('data-n') === n); }); }
  function virs(e) { var b = e.target.closest && e.target.closest('[data-n]'), k = b && b.closest('.gd-k'); if (k && w.matchMedia('(hover: hover)').matches) rada(k, b.getAttribute('data-n')); }
  function nost(e) { var b = e.target.closest && e.target.closest('[data-n]'), k = b && b.closest('.gd-k'); if (k && w.matchMedia('(hover: hover)').matches && !(e.relatedTarget && e.relatedTarget.closest && e.relatedTarget.closest('[data-n]') === b)) rada(k, null); }
  function augsa() { var m = d.querySelector('[data-testid="stMain"]'), t = R.getBoundingClientRect().top - (parseFloat(w.getComputedStyle(d.documentElement).getPropertyValue('--tb-top')) || 70) - 12; if (m && t < 0) m.scrollBy({ top: t }); }
  function klik(e) {
    var b = e.target.closest('[data-n]'), k = b && b.closest('.gd-k'), f, a, el;
    if (k) { rada(k, b.classList.contains('on') && !w.matchMedia('(hover: hover)').matches ? null : b.getAttribute('data-n')); if (b.closest('.gd-kl') && w.matchMedia('(max-width: 860px)').matches) k.querySelector('.gd-b').scrollIntoView({ block: 'center', behavior: 'smooth' }); return; }
    f = e.target.closest('figure[data-ai] .gd-l'); if (f) { f.parentNode.classList.toggle('st'); return; }
    b = e.target.closest('[data-a]'); if (!b) return; a = b.getAttribute('data-a').split(':');
    if (a[0] === 's') { S.s = a[1]; S.q = ''; zimet(); augsa(); }
    else if (a[0] === 'ac') { S.at[a[1]] = S.at[a[1]] ? 0 : 1; b.parentNode.classList.toggle('at', !!S.at[a[1]]); b.setAttribute('aria-expanded', !!S.at[a[1]]); }
    else if (a[0] === 're') { S.s = a[1]; S.q = ''; if (a[2]) S.at[a[2]] = 1; zimet(); el = a[2] ? R.querySelector('[data-a="ac:' + a[2] + '"]') : null; if (el) el.scrollIntoView({ block: 'center' }); else augsa(); }
  }
  function dati(js) { D = JSON.parse(js); if (D.iz && D.iz.n !== IZN) { IZN = D.iz.n; if (sad(D.iz.s)) { S.s = D.iz.s; S.q = ''; } } zimet(); }
  try { var ie = w.sessionStorage.getItem('nhl_gd'); if (ie && !w.__nhlGd) S.s = ie; } catch (e) {}
  if (d.fonts && d.fonts.ready) d.fonts.ready.then(function () { T.forEach(merogs); });
  var t1 = w.setInterval(solis, 1400), t2 = w.setInterval(function () { var v = d.querySelector('.gd-vieta'); if (v && D && (!v.querySelector(':scope > .gd') || !v.classList.contains('gat'))) zimet(); }, 400);
  w.__nhlGd = { v: V, dati: dati, stav: function () { return S; }, izn: function () { return IZN; }, kadrs: kadrs, ain: AIN, beigt: function () { w.clearInterval(t1); w.clearInterval(t2); if (io) io.disconnect(); var r = d.querySelector('.gd-vieta > .gd'); if (r) r.remove(); w.__nhlGd = null; } };
}
"""
