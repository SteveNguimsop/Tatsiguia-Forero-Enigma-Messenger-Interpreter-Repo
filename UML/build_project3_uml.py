"""Editable Project 3 UML source. Run with Python + ReportLab; no app code runs.

Blue rounded boxes retain the historical diagrams' visual conventions.
Coordinates, class members, use cases and sequence messages are editable below.
Scope: integrated project3 at 824bd7b; finalized documentation on December 10, 2026.
"""

from pathlib import Path
import math

from reportlab.lib.colors import HexColor, white
from reportlab.pdfgen import canvas


WIDTH, HEIGHT = 1190, 842
BLUE = HexColor('#2563eb')
INK = HexColor('#172b4d')
PALE = HexColor('#edf4ff')
GRAY = HexColor('#50627b')
ORANGE = HexColor('#a34d00')
OUTPUT = Path(__file__).with_name('Enigma_Messenger_UML_Diagrams_Project3.pdf')


def text(c, x, y, value, size=11, bold=False, color=INK, centered=False):
    c.setFillColor(color)
    c.setFont('Helvetica-Bold' if bold else 'Helvetica', size)
    if centered:
        c.drawCentredString(x, HEIGHT-y, value)
    else:
        c.drawString(x, HEIGHT-y, value)


def line(c, points, dashed=False, color=GRAY, arrow=True):
    c.saveState()
    c.setStrokeColor(color)
    c.setLineWidth(1.15)
    if dashed:
        c.setDash(5, 4)
    path = c.beginPath()
    path.moveTo(points[0][0], HEIGHT-points[0][1])
    for x, y in points[1:]:
        path.lineTo(x, HEIGHT-y)
    c.drawPath(path)
    if arrow:
        x, y = points[-1]
        px, py = points[-2]
        angle = math.atan2(y-py, x-px)
        c.setDash()
        for offset in (-0.45, 0.45):
            c.line(x, HEIGHT-y, x-8*math.cos(angle+offset), HEIGHT-(y-8*math.sin(angle+offset)))
    c.restoreState()


def label(c, x, y, value, color=GRAY):
    c.setFont('Helvetica', 10)
    width = c.stringWidth(value, 'Helvetica', 10)
    c.setFillColor(white)
    c.rect(x-width/2-4, HEIGHT-y-3, width+8, 14, fill=1, stroke=0)
    text(c, x, y, value, 10, color=color, centered=True)


def box(c, x, y, w, title, attributes, methods, subtitle=None, fill=PALE, size=11):
    header = 46 if subtitle else 30
    aheight = max(18, len(attributes)*16+12)
    mheight = len(methods)*16+14
    h = header+aheight+mheight
    c.setFillColor(fill)
    c.setStrokeColor(BLUE)
    c.roundRect(x, HEIGHT-y-h, w, h, 8, fill=1, stroke=1)
    text(c, x+w/2, y+20, title, 13, True, centered=True)
    if subtitle:
        text(c, x+w/2, y+36, subtitle, 9.5, color=GRAY, centered=True)
    for boundary in (y+header, y+header+aheight):
        line(c, [(x,boundary),(x+w,boundary)], arrow=False)
    for i, value in enumerate(attributes):
        text(c, x+12, y+header+17+i*16, value, size)
    for i, value in enumerate(methods):
        text(c, x+12, y+header+aheight+18+i*16, value, size)
    return h


def page(c, number, title, subtitle):
    text(c, 44, 42, 'ENIGMA MESSENGER / TATSIGUIA-FORERO', 10, True, BLUE)
    text(c, 44, 77, title, 24, True)
    text(c, 44, 101, subtitle, 11, color=GRAY)
    line(c, [(44,796),(1146,796)], arrow=False, color=BLUE)
    text(c, 44, 817, 'Project 3 | December 10, 2026 | Integrated source: 824bd7b. Orange: limitation. Dashed: dependency, return or annotation.', 10, color=GRAY)
    text(c, 1146, 817, str(number), 10)


def ellipse(c, x, y, w, rows):
    c.setFillColor(PALE)
    c.setStrokeColor(BLUE)
    c.ellipse(x-w/2, HEIGHT-y-29, x+w/2, HEIGHT-y+29, fill=1)
    for i, row in enumerate(rows):
        text(c, x, y-6*(len(rows)-1)+4+14*i, row, 11, centered=True)


def use_cases(c):
    page(c, 1, 'Use-case model | integrated application', 'Production saves at k=5 and reads through column recovery, including legacy k=1; no master list is used.')
    c.setStrokeColor(BLUE)
    c.roundRect(140, HEIGHT-715, 905, 580, 12, fill=0)
    text(c, 160, 156, 'Enigma Messenger', 13, True)
    text(c, 70, 360, 'Student', 13, True, centered=True)
    for y in (220, 400, 580):
        line(c, [(90,365),(190,y)], arrow=False, color=BLUE)
    ellipse(c,300,220,220,['Start session /','select recipient'])
    ellipse(c,620,220,220,['Validate usernames'])
    ellipse(c,920,220,210,['Pull repository'])
    ellipse(c,300,400,220,['View prior messages'])
    ellipse(c,620,360,220,['Check file exists'])
    ellipse(c,920,360,210,['Column recovery','preferred k: 5, 1'])
    ellipse(c,620,465,220,['Create empty file'])
    ellipse(c,300,580,220,['Send message'])
    ellipse(c,620,580,220,['Append formatted line'])
    ellipse(c,920,580,210,['Five fresh keys +','encrypt / save'])
    ellipse(c,920,675,210,['Commit / push file'])
    for start,end,x,y in [((410,220),(510,220),460,210),
                           ((410,195),(815,195),700,185),
                           ((410,385),(510,360),460,357),
                           ((410,415),(815,385),755,411),
                           ((410,580),(510,580),460,570),
                           ((410,600),(815,675),570,665)]:
        line(c,[start,end],dashed=True)
        label(c,x,y,'<<include>>')
    line(c,[(410,600),(440,620),(805,620),(840,604)],dashed=True)
    label(c,735,620,'<<include>>')
    line(c,[(510,465),(410,420)],dashed=True)
    label(c,452,459,'<<extend>>')
    text(c,610,505,'[file missing]',10,color=GRAY,centered=True)
    text(c,1105,405,'GitHub',12,True,centered=True)
    text(c,1105,422,'UEMR',12,True,centered=True)
    line(c,[(1080,390),(1025,220)],arrow=False,color=BLUE)
    line(c,[(1080,435),(1025,675)],arrow=False,color=BLUE)
    text(c,160,746,'Production: legacy k=1 files are upgraded on save. Column recovery has no deadline or guaranteed exactness.',11)
    text(c,160,767,'Separate experimental CLI: LocalOnlyRepository makes Git calls no-ops; exhaustive recovery can time out.',11)
    c.showPage()


def existing_classes(c):
    page(c,2,'Class model | integrated production','Source: project3 at 824bd7b. MessengerApp delegates to ConversationManager; injected dependencies remain supported.')
    box(c,430,130,330,'MessengerApp',
        ['+ current_user, recipient: str | None','+ git, conversations, validator'],
        ['+ run(); prompt_username(prompt)','+ select_recipient(); send_message()'])
    box(c,45,335,310,'UserValidator',[],
        ['+ is_valid(username): bool','+ conversation_filename(a,b): str','+ users_from_filename(f): (str,str)'])
    box(c,410,335,355,'ConversationManager',
        ['+ repo_path: Path; cipher; breaker; validator','+ current_filename: str | None','+ current_text; last_shift: None | int | tuple'],
        ['+ find_conversation(a,b); match_filename(...)','+ open_conversation(a,b): str; speaker_name(u)',
         '+ append_message(user,text): str','+ save_conversation(f,text): tuple (default)',
         '+ exists(f); conversation_path(f); read/write_file'],size=10)
    box(c,815,335,330,'GitRepositoryManager',
        ['+ repo_path: Path; remote: str','+ DEFAULT_BRANCH = "main"'],
        ['+ run_git(*args, check=True); is_access_denied(s)',
         '+ current_branch(); remote_branch()','+ pull(): bool','+ commit_and_push(files,message): bool'],size=10)
    box(c,220,635,370,'KRCCBreaker',
        ['+ words; max_k=12; preferred_k=(5,1)'],
        ['+ recover(ciphertext,speakers): (key,text)',
         '+ crack(ciphertext,speakers): BreakResult',
         'key: int for k=1, tuple otherwise'],size=10.5)
    box(c,745,635,350,'KRotatingCaesarCipher',
        ['+ k=5 (production); - _rng'],
        ['+ random_shift(previous): tuple',
         '+ encrypt(text,keys); decrypt(text,keys)'])
    line(c,[(430,195),(200,195),(200,335)])
    label(c,290,195,'uses')
    line(c,[(595,250),(595,335)])
    label(c,595,300,'uses')
    line(c,[(760,195),(980,195),(980,335)])
    label(c,865,195,'uses')
    line(c,[(410,410),(355,410)])
    label(c,380,399,'uses')
    line(c,[(490,519),(490,608),(410,608),(410,635)])
    label(c,445,608,'uses')
    line(c,[(690,519),(690,605),(920,605),(920,635)])
    label(c,820,605,'uses')
    text(c,815,550,'GitAccessError extends GitError/RuntimeError.',10,color=GRAY)
    text(c,815,567,'Existing conflict recovery can reset local work.',10,color=GRAY)
    text(c,45,590,'save_conversation still has a legacy int annotation; actual default return is a tuple.',10,color=GRAY)
    c.showPage()


def new_classes(c):
    page(c,3,'Recovery components | production and experiments','Right: integrated column reader. Left/center: cipher and separate exhaustive benchmark; no production exhaustive deadline.')
    box(c,40,135,535,'<<modules>> benchmark_krcc / Project3Messenger',[],
        ['benchmark_krcc.run(max_k,trials,budget,seed,output)',
         'create_messenger(repo_path,k,git,timeout=30.0,**kwargs)',
         'Both explicitly construct the exhaustive k-RCC pair.',
         'Project3Messenger.main(): local-only CLI, outside Git checkouts.'],size=10.5)
    box(c,690,135,455,'LocalOnlyRepository',[],
        ['+ pull(): False','+ commit_and_push(files,message): False'],
        subtitle='Injected into MessengerApp by the local CLI')
    line(c,[(575,190),(690,190)],dashed=True)
    label(c,631,180,'creates')
    box(c,40,350,330,'KRotatingCaesarCipher',
        ['+ k: int; - _rng: random source'],
        ['+ validate_keys(keys): tuple','+ random_keys(previous=None): tuple',
         '+ random_shift(previous_shift): tuple','+ encrypt(text,keys): str',
         '+ decrypt(text,keys): str','- _rotate(text,keys,direction): str'],size=10.5)
    box(c,420,350,350,'KCipherBreaker',
        ['+ cipher: KRotatingCaesarCipher','+ scorer: CipherBreaker',
         '+ timeout: seconds | None','+ candidates_tried: int'],
        ['+ crack(ciphertext,speakers): (tuple,str)',
         'Enumerates all 26**k keys with known k.',
         'Deadline -> raises TimeoutError.'],size=10.5)
    line(c,[(205,261),(205,350)],dashed=True)
    label(c,205,312,'creates')
    line(c,[(550,261),(550,350)],dashed=True)
    label(c,550,312,'creates')
    line(c,[(420,485),(370,485)])
    label(c,395,474,'uses')
    box(c,420,670,350,'CipherBreaker (legacy scorer)',[],
        ['score(text,speakers); load_words(path)'],size=11)
    line(c,[(595,518),(595,670)])
    label(c,595,638,'uses scorer')
    box(c,820,350,330,'KRCCBreaker',
        ['+ words; max_k=12; preferred_k'],
        ['+ crack(ciphertext,speakers): BreakResult',
         '+ recover(ciphertext,speakers): (key,text)',
         '+ column_guess(...); polish(...); candidate_keys(...)',
         '+ crib_guesses(...); name_constraints(...)',
         '+ apply_key(text,key,direction)',
         '+ score(); format_ratio(); word_ratio()',
         '+ crack_file(path); speakers_from_filename(f)',
         '+ solved_filename(...); is_result_file(f)',
         '+ write_result(path,result,group): Path'],
        subtitle='Production; no deadline/confidence rejection',fill=HexColor('#f1f3f6'),size=9.5)
    box(c,820,670,330,'<<dataclass>> BreakResult',
        ['+ k; key; plaintext; seconds', '+ word_ratio; format_ratio'],
        ['+ looks_solved: bool (property)'],fill=HexColor('#f1f3f6'),size=10.5)
    line(c,[(985,582),(985,670)],dashed=True)
    label(c,985,645,'returns')
    text(c,50,566,'random_keys(previous):',11,True)
    text(c,50,584,'Ignores incompatible legacy previous keys.',10.5)
    text(c,50,602,'Excludes a valid previous same-k tuple.',10.5)
    text(c,50,631,'Exhaustive mean k=5: 450.116146 s.',10.5)
    text(c,50,649,'Default 30 s is experimental, not production.',10.5)
    text(c,820,605,'Uses CipherBreaker loader and',10,color=GRAY)
    text(c,820,621,'English frequency constants.',10,color=GRAY)
    text(c,985,297,'Heuristic result, not guaranteed plaintext',10.5,True,ORANGE,centered=True)
    c.showPage()


def sequence(c):
    page(c,4,'Sequence | integrated production message','Default ConversationManager saves k=5 and recovers preferred k=5/1. Verification used only disposable local remotes.')
    xs=[100,285,485,705,905,1100]
    names=['Student','MessengerApp','ConversationManager','KRCCBreaker','KRotatingCaesarCipher','GitRepositoryManager']
    for x,name in zip(xs,names):
        c.setFillColor(PALE)
        c.setStrokeColor(BLUE)
        c.roundRect(x-78,HEIGHT-163,156,34,6,fill=1)
        text(c,x,150,name,10,True,centered=True)
        line(c,[(x,163),(x,742)],dashed=True,arrow=False)
    def msg(a,b,y,title,returned=False):
        line(c,[(xs[a],y),(xs[b],y)],dashed=returned)
        label(c,(xs[a]+xs[b])/2,y-9,title)
    msg(1,5,192,'pull() (configured repository)')
    msg(0,1,235,'username + recipient')
    msg(1,2,270,'open_conversation(a,b)')
    c.setStrokeColor(GRAY)
    c.rect(425,HEIGHT-445,540,145,fill=0)
    text(c,432,316,'alt [existing file]',10,True)
    msg(2,3,344,'recover(ciphertext, speakers)')
    text(c,720,367,'crack: preferred 5/1, name cribs, column scoring',9.5)
    msg(3,2,395,'(int or key tuple, plaintext)',True)
    text(c,432,420,'Raised exception stops save; a wrong guess may NOT raise.',10,True,ORANGE)
    line(c,[(425,425),(965,425)],dashed=True,arrow=False)
    text(c,432,437,'else [missing file]: create empty; last_shift=None',10)
    msg(2,1,466,'plaintext history',True)
    msg(0,1,500,'one synthetic message')
    msg(1,2,533,'append_message(user,text)')
    msg(1,2,570,'save_conversation(filename,text)')
    msg(2,4,603,'random_shift(last_shift) -> five fresh keys (legacy key ignored)')
    msg(2,4,637,'encrypt(updated_text, keys) -> ciphertext')
    text(c,474,662,'Write local file; update last_shift.',10,color=GRAY)
    msg(1,5,699,'commit_and_push([filename], public summary)')
    msg(5,1,732,'True: published / False: no change / GitError',True)
    text(c,45,770,'No production recovery timeout. Access denial preserves commits; conflict reset paths can discard work (not executed).',11,True,ORANGE)
    c.showPage()


def main():
    c=canvas.Canvas(str(OUTPUT),pagesize=(WIDTH,HEIGHT),invariant=1)
    c.setTitle('Enigma Messenger - Project 3 UML - Tatsiguia-Forero')
    c.setAuthor('Steve Tatsiguia and Juan Forero')
    c.setSubject('Implemented architecture and pending integration; source snapshots documented in README')
    use_cases(c)
    existing_classes(c)
    new_classes(c)
    sequence(c)
    c.save()
    print(OUTPUT)


if __name__ == '__main__':
    main()
