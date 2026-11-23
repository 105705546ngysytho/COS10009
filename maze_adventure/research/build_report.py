from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

root = Path(__file__).resolve().parent
out = root / 'COS10009_HD_Band2_Research_SY_THO_NGUYEN.docx'
import json
summary = json.loads((root/'summary.json').read_text())
metadata = json.loads((root/'data/metadata.json').read_text())
doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.27), Inches(11.69)
sec.top_margin = sec.bottom_margin = Inches(.74)
sec.left_margin = sec.right_margin = Inches(.79)
sec.header_distance = sec.footer_distance = Inches(.32)
for name in ('Normal', 'Title', 'Subtitle', 'Heading 1', 'Heading 2'):
    style = doc.styles[name]
    style.font.name = 'Arial'
    style.font.color.rgb = RGBColor(0, 0, 0)
normal = doc.styles['Normal']
normal.font.size = Pt(11)
normal.paragraph_format.line_spacing = 1.12
normal.paragraph_format.space_after = Pt(7)
for name, size in [('Title', 23), ('Heading 1', 17), ('Heading 2', 12)]:
    st = doc.styles[name]
    st.font.size = Pt(size)
    st.font.bold = True
    st.paragraph_format.space_before = Pt(12 if name != 'Title' else 0)
    st.paragraph_format.space_after = Pt(7)
    st.paragraph_format.keep_with_next = True
header = sec.header.paragraphs[0]
header.text = 'COS10009  |  Introduction to Programming'
header.style = doc.styles['Normal']
header.runs[0].font.size = Pt(8)
footer = sec.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
r = footer.add_run('SY THO NGUYEN  |  105705546  |  ')
r.font.size = Pt(8)
field = OxmlElement('w:fldSimple'); field.set(qn('w:instr'), 'PAGE')
footer._p.append(field)
doc.core_properties.author = 'SY THO NGUYEN'
doc.core_properties.title = 'Pathfinding Research for Maze Adventure'
doc.core_properties.subject = 'BFS and A star comparative experiment'

def p(text):
    return doc.add_paragraph(text)

def h(text, level=2):
    return doc.add_heading(text, level)

def page(title):
    heading = h(title, 1)
    heading.paragraph_format.page_break_before = True

def table(headers, rows, widths):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for col, width in zip(t.columns, widths):
        col.width = Inches(width)
    pr = t._tbl.tblPr
    borders = OxmlElement('w:tblBorders')
    for side in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        e=OxmlElement('w:'+side)
        for k,v in [('val','single'),('sz','4'),('color','D9D9D9')]: e.set(qn('w:'+k),v)
        borders.append(e)
    pr.append(borders)
    for i, header_text in enumerate(headers): t.rows[0].cells[i].text=header_text
    repeat=OxmlElement('w:tblHeader'); t.rows[0]._tr.get_or_add_trPr().append(repeat)
    for row in rows:
        cells=t.add_row().cells
        for i,value in enumerate(row): cells[i].text=str(value)
    for ri,row in enumerate(t.rows):
        keep=OxmlElement('w:cantSplit'); row._tr.get_or_add_trPr().append(keep)
        for ci,cell in enumerate(row.cells):
            cell.width=Inches(widths[ci]); cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            tcpr=cell._tc.get_or_add_tcPr()
            margins=OxmlElement('w:tcMar')
            for side in ('top','bottom','left','right'):
                e=OxmlElement('w:'+side);e.set(qn('w:w'),'90');e.set(qn('w:type'),'dxa');margins.append(e)
            tcpr.append(margins)
            shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'E8EDF2' if ri==0 else 'FFFFFF');tcpr.append(shade)
            for para in cell.paragraphs:
                para.paragraph_format.space_after=Pt(1)
                para.paragraph_format.line_spacing=1.04
                for run in para.runs:
                    run.font.size=Pt(9.5);run.bold=(ri==0)
    if len(headers) == 4:
        for row in t.rows:
            for cell in row.cells[1:]:
                for para in cell.paragraphs:
                    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph().paragraph_format.space_after=Pt(1)
    return t


def figure(name, caption):
    para = doc.add_paragraph()
    para.paragraph_format.keep_with_next = True
    run = para.add_run()
    pic = run.add_picture(str(root/'figures'/name), width=Inches(6.65))
    pic._inline.docPr.set('descr', caption)
    para = p(caption)
    for run in para.runs:
        run.font.size = Pt(9)
        run.italic = True


def code(text):
    para = p(text)
    para.paragraph_format.line_spacing = 1.0
    for run in para.runs:
        run.font.name = 'Courier New'
        run.font.size = Pt(9)


doc.add_paragraph('Pathfinding Research for Maze Adventure', 'Title')
p('A comparative study of BFS and Manhattan guided A star')
table(['Author and academic information','Details'],[
('Project title','Maze Adventure – Treasure Hunt'),
('Student name','SY THO NGUYEN'),('Student ID','105705546'),
('Course','COS10009 – Introduction to Programming'),
('University','Swinburne University of Technology'),
('Assessment','Custom Code D/HD; Custom Project HD Band 2'),
('Language and framework','Python and Pygame'),
('Report date','21 November 2026')],[2.35,4.34])
h('Abstract')
p('This study investigates whether the existing A* implementation in Maze Adventure reduces both search work and elapsed time compared with breadth-first search (BFS). A controlled experiment compares unchanged game search functions on 450 generated grids and 900 matched start–goal cases. Five grid sizes, three corridor-loop densities and two query regimes are evaluated using 30 seeds. Each algorithm is timed in seven batches of ten calls per case, while correctness and expansion counts are checked separately.')
p('A* returned a shortest path in every experimental case and generally reduced expansion work. However, fewer expansions did not always produce lower elapsed time. For corner queries on perfect DFS mazes, the median paired A*/BFS time ratio was 1.272, despite an expansion ratio of 0.902. For local queries at loop density 0.4, the time ratio was 0.572. The expected weakness of A* on short local queries was therefore not supported. The results support a workload-specific choice of algorithm and separate measurement of work, latency and correctness.')
h('Research question and contribution')
p('Does Manhattan-guided A* reduce both search work and elapsed search time compared with BFS in the generated mazes of Maze Adventure, and how do maze size, extra corridor density and query range affect the tradeoff?')
p('The contribution is a reproducible application-specific experiment, rather than a new search algorithm. The evidence includes the initial protocol, frozen code, complete grids and endpoints, raw timings, analysis and original figures. The experiment evaluates individual searches; it does not measure game frame rate or campaign difficulty.')

page('1 Background and algorithm reasoning')
h('The grid as a graph')
p('Each floor cell is a vertex. An edge connects two orthogonally adjacent floor cells, with a cost of one step. Walls remove possible vertices and edges. A returned path includes its start and goal, so its cost is len(path) minus one. BFS stores a FIFO frontier and visits cells in increasing distance layers. Because all edges have the same cost, the first discovery of a cell gives a shortest route to it. Parent links reconstruct that route without copying an entire path at every expansion.')
p('The Python deque provides efficient appends and removals at either end [4]. The game uses append and popleft for BFS. Replacing this queue with list.pop(0) would introduce a different cost profile; this experiment preserves the actual implementation. On a finite graph BFS takes O(V + E) work and O(V) auxiliary storage. A grid has at most four neighbors per cell, so E grows linearly with V.')
h('Heuristic search and its guarantee')
p('Hart, Nilsson and Raphael [1] formulate heuristic search using an evaluation of the cost already incurred plus an estimate of the remaining cost. In this game, A* uses f(n) = g(n) + h(n), with Manhattan distance h(n) = |x − goal_x| + |y − goal_y|. A lower-bound estimate supports shortest-path search. For this orthogonal unit-cost grid, one move changes only one coordinate by one; walls cannot reduce the necessary coordinate displacement. Thus Manhattan distance never overestimates the remaining route, and adjacent cells satisfy h(u) ≤ 1 + h(v). This is consistency. For example, from (1,1) to (4,3), h = 5 even if a wall forces a longer actual route.')
p('The implementation stores (f, g, coordinate) tuples in a heap, updates a neighbor when a shorter g is found, and ignores stale heap entries. Python heapq removes the smallest item [5]. With equal f, the tuple orders smaller g first, then coordinates. This policy is part of the measured implementation. A different tie policy may change work without changing the shortest-path length. Under these grid and consistency assumptions, heap operations give an O(V log V) worst-case bound; this does not predict the measured constant factors.')
h('What the literature does and does not establish')
p('Dechter and Pearl [2] examine computational optimality through node expansions relative to algorithm classes and problem domains. Their analysis distinguishes conditions on heuristic information and consistency. This is different from a claim that a particular Python implementation has the lowest elapsed time. Consequently, this study measures expansions and time independently rather than interpreting path optimality as a speed guarantee.')
p('Sturtevant [3] shows why grid benchmarks should use clearly described maps and problem sets: map families have different properties and can produce different performance. This study follows that principle by archiving every input and separating topology and query regimes. Its application-specific DFS family is useful for the game but cannot establish performance on all game maps.')

page('2 Research design and controls')
p('The protocol was written before measurement and its SHA-256 is recorded with the results. H1 predicted fewer A* expansions on long queries. H2 predicted that fewer expansions would not necessarily mean lower elapsed time. H3 predicted that local queries would offer less opportunity to recover the cost of heuristic and heap operations. These predictions were retained after the experiment.')
table(['Factor','Values and rationale'],[
('Grid size','11, 15, 19, 25 and 31 cells per side; the five dimensions used by the current game.'),
('Loop density','0.0, 0.2 and 0.4 of eligible internal divider walls. Zero is a perfect-maze control; 0.2 and 0.4 bracket typical looped layouts.'),
('Generator seed','0 to 29 for each size. The same base DFS tree is reused across densities.'),
('Corner query','(1,1) to (size−2,size−2); a repeatable long-range scenario.'),
('Local query','A seeded floor start and a seeded target six base-maze steps away; endpoints stay fixed across densities.'),
('Matched algorithms','Existing BFS and A*, same grid, endpoints, neighbor order and unit costs.')],[1.4,5.29])
p('There are 5 × 3 × 30 = 450 grids and two queries per grid, giving 900 paired cases. This is a factorial experimental corpus, not a replay of the 50 campaign stages. Local endpoints are selected on the original tree; added corridors can shorten their distance to two or four steps. Opened-wall sets are not necessarily nested between densities, because random.sample can choose different sets for different sample sizes. Density is rounded up to a whole number of eligible walls.')
h('Correctness and measurement separation')
p('An independent distance-only BFS oracle uses direct grid indexing rather than the game neighbor helper. Every returned path is checked for endpoints, floor membership, orthogonal adjacency and shortest length. Eight additional algorithm-fixture checks cover a known route, start equal to goal, unreachable target and invalid start. A separately instrumented replica must return exactly the same path as its baseline before its expansion count is accepted. These checks cover the research harness and corpus, not the complete game.')
h('Timing protocol')
p('Case order is shuffled with seed 20261121; algorithm order is shuffled within each of seven rounds. Three untimed calls per algorithm warm up each case. Each timed batch contains ten complete searches, including path reconstruction. Generation, checks, counters and file writing are excluded. Garbage collection is disabled only during a batch and then restored. There are 12,600 batches and 126,000 timed calls, with no observation removed.')
p('perf_counter_ns supplies integer elapsed-time readings [6]. The clock reports a 1 ns resolution, which is not a guarantee of 1 ns measurement accuracy. Python timeit recommends repeated measurement and discusses minimum timings and garbage-collection effects [7]. This study uses the preselected median batch mean to describe typical observed cost, with randomized pairing to reduce order effects. Minimum-time summaries are an additional exploratory sensitivity check.')

page('3 Timing results and uncertainty')
figure('timing.png','Figure 1. Median paired A*/BFS elapsed-time ratios by size. Error bars show 95% seed-bootstrap intervals; each point has 30 seed cases. Below 1 favors A*.')
table(['Query / density','Median ratio','95% interval','A* wins'],[
(f"{s['regime'].capitalize()} / {s['density']:.1f}",f"{s['time_ratio']:.3f}",f"{s['ci_low']:.3f}–{s['ci_high']:.3f}",f"{s['astar_wins']} / {s['n']}") for s in summary['groups']],[1.9,1.25,1.9,1.64])
p('Table 1 combines five sizes within each query/density group. A ratio is calculated for each matched case before taking the median. These values are not the ratio of the two group median times. The interval resamples whole seed clusters across sizes, using 2,000 bootstrap samples and seed 20261122. Repeated calls estimate timing stability; they do not increase the number of independently generated seed blocks.')
h('The effect depends on the workload')
p('For perfect-maze corner queries, A* lost all 150 timing comparisons. Its median paired ratio of 1.272 represents about 27.2% more time than BFS. Adding loops changed that result: the corner median was 0.917 at density 0.2 and 0.949 at density 0.4. The latter interval crosses 1, so the aggregated evidence at density 0.4 does not establish a clear median timing advantage under this resampling analysis. Individual cases also vary substantially.')
p('Local queries favor A* more consistently. At density 0.4 it won 144 of 150 cases, with a median ratio of 0.572, or about 42.8% less time. The overall ratio across 900 cases is 0.827, but the equal mixture of regimes is an experimental choice, not an estimate of the game’s real workload. Reporting that single number alone would hide the opposite result on perfect-maze corner queries.')

p('As an exploratory check, ratios based on the minimum batch mean keep the same group-level direction: perfect-maze corners remain slower for A*, while all local groups remain faster. The raw observations are preserved so this alternative summary can be inspected. It does not remove single-session or machine effects.')

page('4 Search work and interpretation')
figure('expansions.png','Figure 2. Median paired expansion ratios. An expansion enumerates neighbors of a non-goal cell. These counts are collected outside timed searches.')
table(['Query / density','Expansion ratio','BFS median µs','A* median µs'],[
(f"{s['regime'].capitalize()} / {s['density']:.1f}",f"{s['expansion_ratio']:.3f}",f"{s['bfs_us']:.2f}",f"{s['astar_us']:.2f}") for s in summary['groups']],[1.9,1.55,1.62,1.62])
p('All 1,800 algorithm-case paths passed the shortest-path checks, and all 1,800 profile paths matched their baselines. H1 is supported at the group-median level: each corner group has an expansion ratio below 1. H2 is supported by a direct counterexample: the perfect-maze corner expansion ratio is 0.902, approximately 9.8% less work by this metric, yet its time ratio exceeds 1. H3 is not supported: local queries show larger proportional timing gains than corner queries in all three density groups.')
h('Mechanisms and alternative explanations')
p('A* performs heuristic calculations, heap operations and additional dictionary updates; BFS has a simpler queue. These implementation costs plausibly offset modest expansion savings in perfect mazes. This is an interpretation: the experiment did not isolate each operation or tune the implementations. In particular, the existing A* retains an f_score dictionary, which a leaner implementation might avoid. The evidence compares the shipped functions, not the best possible versions of either algorithm.')
p('Manhattan distance can direct a local search toward its nearby target while BFS spreads across branches. Corner queries can produce many equal-f candidates; the existing smaller-g tie rule may prolong exploration before the goal is removed. More loops do not monotonically improve A* performance here. A controlled tie-break ablation and heuristic-error measurements would be needed to identify how much these mechanisms explain. They are follow-up questions, not measured conclusions.')


page('5 Program design and practical implications')
h('Abstraction enables comparison')
p('Both searches expose the same contract: search(maze, start, goal) returns a coordinate path or an empty list. The benchmark can therefore select a function from a small dictionary without changing the query construction, validation or timing code. The grid is plain data, and the functions do not require a Pygame window. This separation makes an algorithm independently explainable and measurable.')
code("algorithms = {'bfs': bfs, 'astar': astar}\npath = algorithms[name](grid, start, goal)\nvalidate(grid, start, goal, path, expected_distance)")
p('The generator, pathfinding functions, experiment driver and analysis have separate responsibilities. The driver passes grid and endpoint values explicitly. The archive freezes the two game modules rather than importing a changing working copy. This prevents a later gameplay edit from silently changing the research implementation. The analysis consumes saved records instead of recomputing searches, so a chart change cannot alter measured evidence.')
h('How the existing game uses the result')
p('In enemy.py the chase logic caches a path, recomputing when the target changes, the path is empty or its first cell no longer matches the enemy position. The measured search costs therefore do not occur unconditionally for every ghost on every frame. The local-query findings support retaining A* as a reasonable current choice for chase planning, but do not establish the optimal policy for actual player movement.')
p('The game loop targets 60 updates per second. These microsecond-scale search measurements cannot demonstrate that the whole game meets a frame budget: drawing, audio, input, target changes, enemy count and other logic are outside the experiment. A useful next measurement would record real start–goal requests and replan frequency during representative play, then profile complete frames with active ghosts.')
h('Recommendations with their evidence limits')
p('Keep the public pathfinding interface stable. Avoid replacing A* everywhere based on the perfect-maze result, or replacing BFS everywhere based on the aggregate ratio. If the game needs a dedicated long-range route on a tree-like maze, BFS is a credible candidate for a workload-specific comparison. A runtime dispatcher would need its own evidence: estimating the workload also costs time and could overfit these synthetic cases.')
p('A focused next experiment would compare smaller-g and larger-g tie-breaking on identical archived inputs, using a separate declared protocol. Another would reuse actual chase traces on looped maps. Any change should still preserve valid shortest paths under the same cost model. These recommendations follow from measured tradeoffs without claiming that an unmeasured optimization has already improved play.')
h('Learning demonstrated')
p('The study connects queues, priority queues, dictionaries, loops, decomposition and explicit data flow to a design decision. Its strongest lesson is that a mathematically correct optimization criterion may differ from a practical runtime objective. Reporting the rejected local-query prediction is part of evidence-based reasoning. Personal reflection and an oral explanation should be based on the student’s own understanding of this code and data.')

page('6 Validity reproducibility and assessment evidence')
h('Threats to validity')
p('Internal validity: paired inputs and randomized order reduce systematic differences, but one macOS session is exposed to background activity, CPU frequency changes and interpreter warm-up. Garbage-collection suppression makes the comparison controlled but less representative of full gameplay. Untimed replicas avoid counter overhead but can drift from their baselines; exact path agreement is checked, while source review remains necessary. The independent oracle shares BFS’s underlying principle, so it is not a proof free of common assumptions.')
p('External validity: only one DFS-based family, five modest sizes and two endpoint regimes were studied. No weighted terrain, diagonals, disconnected generated maps, moving obstacles or simultaneous ghost coordination were timed. The local scenario fixes six steps in the base maze, not in each looped maze. Thus query regime includes endpoint placement and route structure as well as distance; it does not isolate distance as a causal factor. Different seeds at different sizes are not equivalent scaled maps.')
p('Statistical validity: there are 30 seed blocks, not 126,000 independent samples. Seed-cluster intervals describe resampling variation within this design and exclude hardware and workload uncertainty. The confidence intervals are descriptive, with no multiple-comparison correction or formal significance claim. Frontier entries are recorded as a structural proxy, not a measurement of memory bytes. No observations were discarded.')
h('Execution environment and evidence trail')
p(f"Measurement used CPython 3.13.5 on {metadata['cpu']}, macOS 15.7.4, x86_64. The run began at 23:15:49 and ended at 23:16:19 on 21 November 2026, Asia/Ho_Chi_Minh (UTC+7). Timing used mach_absolute_time through perf_counter_ns. Full version strings, source hashes and UTC timestamps are in data/metadata.json. Analysis ran separately under Python 3.12 with NumPy and Matplotlib.")
p('From the research directory, run python3 benchmark.py --output rerun_data with Python 3.13.5 to collect a new dataset. Install requirements-analysis.txt in a separate environment, then run analyze.py --data rerun_data --output rerun_analysis. A fresh output directory preserves the supplied evidence. The archive contains every grid and endpoint, 12,600 raw timing rows, 1,800 metric rows and 900 paired-analysis rows. Exact timings will vary; matched inputs and algorithmic counts should be reproducible.')
h('How this addresses HD Band 2')
p('The Advanced route asks for a clear research question, a method and collected evidence with primary references [8]. Sections 1–2 establish the question and rationale; Sections 2–4 and the archived dataset establish the experiment; Sections 5–6 discuss design and limitations. The marking summary [9] also considers required lower-band work, custom-program quality and reflection. This report contributes research evidence; it does not establish completion of those other requirements or guarantee a mark.')
p('Assistance disclosure: Codex helped prepare the research code, execute the experiment, analyze the data and draft this report at the student’s request. The results are measured, not invented. This report does not claim independent student execution or a recorded video. The accompanying walkthrough notes support explanation; the student remains responsible for understanding and accurately declaring the work under the unit’s requirements.')

page('7 References and evidence index')
p('Primary research papers and official implementation documentation are used below. Online sources were accessed on 21 November 2026. The Python documentation is the maintained 3.13 branch; the measured interpreter was 3.13.5.')
references = [
('[1]','Hart, P. E., Nilsson, N. J., & Raphael, B. (1968). A formal basis for the heuristic determination of minimum cost paths. IEEE Transactions on Systems Science and Cybernetics, 4(2), 100–107. https://doi.org/10.1109/TSSC.1968.300136', 'Original paper: https://ai.stanford.edu/~nilsson/OnlinePubs-Nils/PublishedPapers/astar.pdf'),
('[2]','Dechter, R., & Pearl, J. (1985). Generalized best-first search strategies and the optimality of A*. Journal of the ACM, 32(3), 505–536. https://doi.org/10.1145/3828.3830', 'Original paper copy: https://procaccia.info/courses/15780/readings/dechter_and_pearl.pdf'),
('[3]','Sturtevant, N. R. (2012). Benchmarks for grid-based pathfinding. IEEE Transactions on Computational Intelligence and AI in Games, 4(2), 144–148. https://doi.org/10.1109/TCIAIG.2012.2197681', 'Author manuscript: https://www.cs.du.edu/~sturtevant/papers/benchmarks.pdf'),
('[4]','Python Software Foundation. (n.d.). collections — Container datatypes. Python 3.13 documentation.', 'https://docs.python.org/3.13/library/collections.html#collections.deque'),
('[5]','Python Software Foundation. (n.d.). heapq — Heap queue algorithm. Python 3.13 documentation.', 'https://docs.python.org/3.13/library/heapq.html'),
('[6]','Python Software Foundation. (n.d.). time — Time access and conversions. Python 3.13 documentation.', 'https://docs.python.org/3.13/library/time.html#time.perf_counter_ns'),
('[7]','Python Software Foundation. (n.d.). timeit — Measure execution time of small code snippets. Python 3.13 documentation.', 'https://docs.python.org/3.13/library/timeit.html'),
('[8]','Custom Code Proposal D_HD. (n.d.). Supplied COS10009 assessment document, pp. 1–3; read with the supplied Custom Project HD band 2 task text.', ''),
('[9]','Introduction to Programming: Marking Rubric Summary. (n.d.). Supplied assessment rubric, p. 1. Filename: MarkingRubricSummary(4)-1-1.pdf.', '')]
for number, citation, link in references:
    para = p(number+' '+citation+ ('\n'+link if link else ''))
    para.paragraph_format.space_after = Pt(8)
    for run in para.runs: run.font.size = Pt(9)
h('Evidence locations')
p('PROTOCOL.md records the initial plan. snapshot/ contains the measured game functions. benchmark.py generates and measures cases; analyze.py produces summary.json, paired_results.csv and figures/. data/ retains the complete corpus and raw observations. README.md explains reproduction and field definitions. WALKTHROUGH.md supports an interview or a future recording. MANIFEST_SHA256.json identifies the packaged artefacts.')
for element in list(doc.element.iter(qn('w:pBdr'))) + list(doc.styles.element.iter(qn('w:pBdr'))):
    element.getparent().remove(element)
doc.save(out)
print(out)
