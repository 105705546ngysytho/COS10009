from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

out = Path('/Users/ngysytho/Downloads/COS10009_Learning_Summary_Report_SY_THO_NGUYEN_Revised.docx')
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
doc.core_properties.title = 'COS10009 Learning Summary Report'
doc.core_properties.subject = 'Portfolio self assessment and reflection'

def p(text):
    return doc.add_paragraph(text)

def h(text, level=2):
    return doc.add_heading(text, level)

def page(title):
    doc.add_page_break()
    h(title, 1)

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

doc.add_paragraph('COS10009 Learning Summary Report', 'Title')
p('Portfolio self assessment and reflection')
for label,value in [('Student name','SY THO NGUYEN'),('Student ID','105705546'),
                    ('University','Swinburne University of Technology'),
                    ('Course','COS10009 – Introduction to Programming'),
                    ('Custom assessment','Custom Code D/HD'),
                    ('Project','Maze Adventure – Treasure Hunt'),
                    ('Language and framework','Python and Pygame'),
                    ('Report date','21 November 2026')]:
    para=doc.add_paragraph();para.paragraph_format.space_after=Pt(3)
    para.add_run(label+': ').bold=True;para.add_run(value)
h('Purpose and scope')
p('This report summarises my programming learning across the COS10009 portfolio and explains how the custom game brings those concepts together. Its central focus is the progression from small input and calculation exercises to structured data, graphical interaction, search algorithms and a modular application. The current game source defines five themed maps with ten stages each.')
h('Self assessment')
p('My proposed grade is High Distinction. The basis for this goal is the breadth of programming concepts represented in the portfolio and the integration of procedural design, searching, state management and file handling in the custom project. The number of features alone does not establish a grade; the quality of the code, my ability to explain it and the required assessment evidence are more important.')
p('Official task completion, test sign-offs, tutor feedback and the final grade remain subject to the course assessment process. This report does not treat source-file availability as proof that a task has been accepted. Earlier project test results are distinguished from the later 50-stage revision, which has not been verified by those results.')
h('Evidence basis')
p('The evidence discussed below comprises local coursework source files, the custom project, its README and its development verification notes. These provide concrete examples for reflection. They should accompany the submitted portfolio and be read alongside the official unit requirements and assessment records.')

page('Portfolio evidence and programming foundations')
p('The following index identifies specific local artefacts and the concepts they demonstrate. Paths are relative to the COS10009 project folder. The entries identify evidence locations, not official completion results.')
table(['Artefact', 'Relevant programming evidence'],[
('week2.py', 'Input conversion, arithmetic, returned values and separate calculation functions.'),
('Week6/track_file_handling.py', 'Reading structured records, lists, loops, file handling and a Track class.'),
('binary_search.py', 'Iterative searching with bounds and a midpoint; requires sorted input.'),
('Distintion/9.2/shape_moving-1.py', 'Pygame keyboard input, frame updates and screen boundary checks.'),
('HighDistintion/9.4/maze_creation.py', 'Recursive maze search, visited markers, base cases and path display.'),
('Distintion/11.3/ruby_shape_moving.rb', 'Gosu update and draw methods, movement bounds, colour and size changes.'),
('hello_world.c', 'A C main function, a helper procedure and formatted output.'),
('maze_adventure/', 'Procedural game modules, DFS, BFS, A*, enemy states, JSON data and tests.')
], [2.65,4.04])
h('Input processing and output')
p('The food-supply calculation in week2.py separates reading values from multiplying the number of bears by the food requirement. Integer and floating-point conversions make the intended data types explicit. Returning a calculation result allows main() to decide how to display it. This example also shows a useful distinction: rounding a numeric value does not necessarily display a fixed number of decimal places; output formatting must be chosen separately.')
h('Lists records and decomposition')
p('The track-reading exercise uses a list to hold several records and separate functions to read and print them. Its while loop has a counter, a stopping condition and a clear update. A Track instance groups a name and location. The custom game uses dictionaries for comparable record-like data, showing that organised data does not require the same programming style in every task.')
p('These examples make data flow visible: one function obtains information, another processes it, and another presents it. That separation is the foundation for understanding and changing a larger program.')

page('Learning through graphics and algorithms')
h('Graphical input and changing state')
p('The Pygame shape exercise separates initialisation, update and drawing. Keyboard input changes the rectangle coordinates, while the drawing function displays the current position. Boundary checks use the screen dimensions and shape size to keep the entire rectangle visible. The example uses global coordinates; the later custom game improves on this arrangement by passing state records explicitly.')
p('The Ruby Gosu exercise expresses similar ideas through a library-based window class. Its update method processes movement, draw displays the square, and button_down changes colour or size. The important connection is that input, state changes and rendering remain separate responsibilities even when the language and library organise them differently.')
h('Recursive search and termination')
p('The maze-search exercise in HighDistintion/9.4 uses a recursive search(cell_x, cell_y) function. It rejects blocked or already visited cells, marks a valid cell as visited, and stops successfully when it reaches the right-hand edge. It explores neighbouring cells and returns a path when a branch succeeds. Returning None identifies an unsuccessful search.')
p('The visited marker prevents repeated exploration, while the base case prevents a successful path from continuing indefinitely. The walk() function marks the returned route for display. This distinction between finding a path and displaying it is useful when diagnosing whether an error is in the search logic or the graphics.')
h('Searching and algorithm choice')
p('The iterative binary-search exercise narrows a sorted sequence using left and right bounds. In contrast, maze searches operate on connected cells. The custom project implements BFS with a queue and A* with a priority queue. Both maintain parent links so they can reconstruct a route, rather than merely reporting that a destination exists.')
p('BFS is appropriate for shortest paths on an unweighted grid. A* adds a Manhattan-distance estimate to the cost already travelled. With four-direction movement and uniform step costs, that estimate supports shortest-path search. These are algorithmic design properties; they are not measured claims that one implementation runs faster in this project.')
h('Programming across languages')
p('The local C example demonstrates a helper procedure called from main(). Python, Ruby and C use different syntax and library conventions, but sequence, selection, repetition and decomposition remain relevant. The evidence supports a comparison of these basic ideas without assuming that every language exercise or assessment task has been completed.')

page('Custom project design and current implementation')
p('Maze Adventure – Treasure Hunt applies the portfolio concepts in a desktop Python/Pygame game. The current source defines five map themes and 50 sequential stages. A fresh maze is generated for each stage attempt; the theme changes the visual treatment and difficulty rather than supplying the maze layout as an image.')
table(['Map theme', 'Stages', 'Grid size', 'Ghosts'],[
('Mosswood Ruins', '1 to 10', '11 × 11', '2 to 5'),
('Sunken Crypt', '1 to 10', '15 × 15', '5 to 8'),
('Ember Catacombs', '1 to 10', '19 × 19', '8 to 11'),
('Violet Abyss', '1 to 10', '25 × 25', '11 to 14'),
('Frost Citadel', '1 to 10', '31 × 31', '14 to 17')
], [2.6,1.25,1.4,1.44])
h('Functional structure')
p('main.py handles the event loop and input. game.py coordinates stage initialisation, score changes and screen states. maze.py supplies grid helpers and generation; player.py handles movement, collection and damage. enemy.py manages enemy behaviour, while pathfinding.py contains reusable searches. render.py and dungeon_art.py draw the interface and artwork. storage.py handles JSON records, audio.py plays sound, and powerups.py manages pickups and the lantern pulse.')
p('The game is procedural: functions operate on dictionaries, lists and explicit parameters. This applies to the custom runtime, not to every earlier exercise, some of which use classes or globals. Levels are loaded from data/levels.json, so difficulty can be adjusted without duplicating the game loop for each stage.')
h('Gameplay and state')
p('The player collects all required treasures and keys before entering the exit. Ghosts use PATROL, CHASE, SEARCH and RETURN states. Detection follows walkable corridor distance, and chase movement uses A*. Three ghost types differ in movement interval. Optional shield, speed and healing pickups, together with the Space-key lantern pulse, provide escape choices.')
p('The stage-selection screen presents all 50 stages with completed, available and locked states. Unlock progress is saved separately from high scores. Selecting a stage begins a fresh score, while continuing to the next stage carries the current score forward. An unfinished maze is not saved. Final victory occurs only after Map 5 Stage 10.')
h('Generation and presentation')
p('An explicit stack implements randomized DFS backtracking. A second pass opens selected internal walls to create alternate routes while retaining the outer boundary and pillars. Pygame draws the maze and interface; optional generated artwork supplies the menu background and Ember character. Synthesized music and effects are separate from gameplay rules.')

page('Validation design decisions and remaining work')
h('Evidence of testing')
p('The development record documents successful automated checks for earlier project versions. The survival revision recorded 22 existing tests and four additional power-up tests passing in separate runs. Those checks covered areas such as maze connectivity, safe placement, movement, pathfinding, enemy transitions, pause behaviour, storage and abilities.')
p('That evidence has a clear limit. The subsequent expansion to 50 stages and the stage-selection screen was implemented without running the game or tests again. Tests that assume the earlier five-level configuration therefore require revision. Historical screenshots and passing results must not be presented as verification of the current campaign.')
p('An earlier scripted objective route also disabled enemies. It supports collection and progression logic for that version, but it does not show that a human player can complete the final difficulty settings. Full playtesting of the 50 stages, active enemies, time limits and saved unlock progression remains outstanding.')
h('Design decisions that support explanation')
p('Separating game logic from drawing makes the rules easier to inspect without a visible window. Seeded random generation makes a layout reproducible. The iterative DFS stack avoids relying on deep recursive calls during generation, while the separate recursive coursework exercise still demonstrates recursion directly.')
p('The leaderboard uses a standalone descending insertion sort. Its quadratic time complexity is reasonable for a small top-ten list, although it would be unsuitable for a large dataset. BFS takes O(V + E) time; on a bounded-degree grid, the heap-based A* implementation has O(V log V) worst-case time. These complexity descriptions explain choices rather than replace empirical validation.')
h('Priority work before submission')
p('First, update configuration-dependent tests for all 50 stages and check the transitions between stages 10 and 11, 20 and 21, and the final stage. Next, verify stage locks, replay score resets, unlock persistence after restart, and behaviour when a JSON file is missing or invalid. Then playtest the campaign with enemies active, particularly the timed fifth map.')
p('The final portfolio should include the source version being assessed, current execution evidence and a design report containing the required structure chart, data dictionary and behaviour description. Official task results and feedback should be matched to their assessment records. Any required interview or demonstration must be completed through the course process.')
h('Research status')
p('No BFS-versus-A* benchmark experiment, experimental dataset or research conclusion is included in this project. Phase 5 research was outside the implementation scope. If separate research evidence is required for the proposed grade, it must be completed and assessed independently of the implemented search functions.')

page('Reflection and future development')
h('The main lesson I take from this work')
p('The strongest lesson is that a program needs to be explainable as well as visually convincing. A working interface does not establish that every rule and edge case is correct. The progression from short exercises to the custom game makes the value of small functions clearer: each should have a defined purpose, explicit inputs and a result that can be checked.')
p('The early shape exercise keeps coordinates in global variables, whereas the custom game passes player and game records between functions. This makes dependencies visible and helps explain which part of the program is responsible for a change.')
h('Challenges and what helps')
p('Search algorithms require careful attention to termination, visited cells and unsuccessful branches. Interactive programs add timing and state transitions to that reasoning. Pausing must freeze relevant timers, damage must not repeat on every frame, and a screen change must not accidentally preserve the wrong score. Tracing a small example is more useful than changing several unrelated parts at once.')
p('Beginning with a small working behaviour makes later changes easier to assess. Expanding the project from five levels to 50 stages shows how implementation can move ahead of testing and documentation. Updating those supporting artefacts is part of completing the feature.')
h('What interests me and what I need to improve')
p('Graphical programming connects abstract data with visible behaviour. A search path, a moving character or a locked stage makes the effect of a decision easier to observe. I also find the shared concepts across Python, Ruby and C useful because they encourage reasoning about the solution before concentrating on syntax.')
p('My next priorities are to make test coverage follow the current requirements, explain the search and state-transition logic confidently, and maintain concise design documentation as features change. For future work, I would record expected behaviour and boundary cases before expanding the interface, preserve a known working version, and review each change against those expectations.')
h('Development assistance and responsibility')
p('AI assistance contributed to the custom project’s code, generated artwork and document editing. I remain responsible for reviewing the submission, explaining its behaviour and acknowledging that assistance in accordance with the applicable assessment requirements.')
h('Closing assessment')
p('My High Distinction goal depends on demonstrated understanding and the final assessed evidence, including the outstanding validation work. The improvement I want to carry forward is the ability to justify a design with clear reasoning and evidence.')

# Remove inherited title rules from the runtime default document template.
for element in (doc._element, doc.styles.element):
    for border in list(element.iter(qn('w:pBdr'))):
        border.getparent().remove(border)
for para in doc.paragraphs:
    para.paragraph_format.widow_control = True
doc.save(out)
print(out)
