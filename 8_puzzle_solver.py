import time
import os
import sys
import json
import subprocess
import textwrap

def install(package):
    subprocess.check_call([sys.executable, "-m", "pip", "install", package])
try:
    from tabulate import tabulate, SEPARATING_LINE
except ImportError:
    install("tabulate")
    from tabulate import tabulate, SEPARATING_LINE
try:
    import pyperclip
except ImportError:
    install("pyperclip")
    import pyperclip


def print_board(board):
    grid = [board[i:i+3] for i in range(0, 9, 3)]
    output=tabulate(grid, tablefmt="simple_grid")
    print(textwrap.indent(output, "        "))


def inversion(state):
    '''checks if the initial state is solvable, by checking the number of inversions'''
    inversions = 0
    for i in range(len(state)):
        if state[i] == 0:
            continue
        for j in range(i + 1, len(state)):
            if state[j] == 0:
                continue
            if state[i] > state[j]:
                inversions += 1
    return inversions


def find_neighbours(board):
    '''generates neigbours of the current board state by trying to move the empty spot upwards, downwards, left and right'''
    zind=board.index(0)
    zrow=zind//3
    zcol=zind%3
    neighbours=[]

    #up
    state=board.copy()
    if zrow-1>=0:
        ele=state[zind-3]
        state[zind-3]=0
        state[zind]=ele
        neighbours.append(state)

    #down
    state=board.copy()
    if zrow+1<=2:
        ele=state[zind+3]
        state[zind+3]=0
        state[zind]=ele
        neighbours.append(state)

    #left
    state=board.copy()
    if zcol-1>=0:
        ele=state[zind-1]
        state[zind-1]=0
        state[zind]=ele
        neighbours.append(state)

    #right
    state=board.copy()
    if zcol+1<=2:
        ele=state[zind+1]
        state[zind+1]=0
        state[zind]=ele
        neighbours.append(state)

    return neighbours


def heuristic(board,goal):
    '''returns the heuristic of the state, the heuristic being the manhattan distance of each element from its goal position'''
    h=0
    for i in range(1,len(board)):
        eind=board.index(i)
        erow=eind//3
        ecol=eind%3
        gind=goal.index(i)
        grow=gind//3
        gcol=gind%3
        h=h+(abs(grow-erow)+abs(gcol-ecol))
    return h


def bfs(start,goal):
    nvisit=0
    queue=[]
    visited=set()
    parent={}
    parent[tuple(start)]=[]
    queue.append(start)
    visited.add(tuple(start))
    while queue:
        state=queue.pop(0)
        nvisit+=1
        if state==goal:
            break
        neighbours=find_neighbours(state)
        for neighbour in neighbours:
            if tuple(neighbour) not in visited:
                parent[tuple(neighbour)]=state
                queue.append(neighbour)
                
                visited.add(tuple(neighbour))
    path=[]
    curr=goal

    while parent[tuple(curr)]!=[]:
        path.append(curr)
        curr=parent[tuple(curr)]
    path.append(start)
    nsol=len(path)-1
    result={'nvisit':nvisit,'nsol':nsol,'path':path[::-1]}
    return result


def bestfirst(start,goal):
    nvisit=0
    OPEN=[]
    c=0
    CLOSED=[]
    parent={}
    visited=set()
    visited.add(tuple(start))
    parent[tuple(start)]=[]
    h=heuristic(start,goal)
    OPEN.append([h,c,start])
    c+=1
    while OPEN:
        OPEN.sort()
        state=OPEN.pop(0)[2]
        nvisit+=1
        CLOSED.append(state)
        if state==goal:
            break
        neighbours=find_neighbours(state)
        for neighbour in neighbours:
            if tuple(neighbour) not in visited:
                
                parent[tuple(neighbour)]=state
                h=heuristic(neighbour,goal)
                OPEN.append([h,c,neighbour])
                visited.add(tuple(neighbour))
                c+=1
    path=[]
    curr=goal

    while parent[tuple(curr)]!=[]:
        path.append(curr)
        curr=parent[tuple(curr)]
    path.append(start)
    nsol=len(path)-1
    result={'nvisit':nvisit,'nsol':nsol,'path':path[::-1]}
    return result


def astar(start,goal):
    #element in open -> (f,counter,state)
    nvisit=0
    OPEN=[]
    openset=set()
    CLOSED=set()
    parent={}
    parent[tuple(start)]=[]
    h=heuristic(start,goal)
    f=h
    OPEN.append([f,0,start])
    openset.add(tuple(start))
    g={tuple(start):0}
    c=1
    while OPEN:
        OPEN.sort()
        curr=OPEN.pop(0)
        currstate=curr[2]
        openset.remove(tuple(currstate))
        nvisit+=1
        if currstate==goal:
            break
        CLOSED.add(tuple(currstate))
        neighbours=find_neighbours(currstate)
        for neighbour in neighbours:
            if tuple(neighbour) in CLOSED:
                continue
            newg=g[tuple(currstate)]+1
            h=heuristic(neighbour,goal)
            if tuple(neighbour) not in g or newg<g[tuple(neighbour)]:
                g[tuple(neighbour)]=newg
                parent[tuple(neighbour)]=currstate
                f=h+g[tuple(neighbour)]
                if tuple(neighbour) in openset:
                    OPEN = [j for j in OPEN if j[2] != neighbour]
                OPEN.append([f, c, neighbour])
                
                openset.add(tuple(neighbour))
                c += 1
    path=[]
    curr=goal
    while parent[tuple(curr)]!=[]:
        path.append(curr)
        curr=parent[tuple(curr)]
    path.append(start)
    nsol=len(path)-1
    result={'nvisit':nvisit,'nsol':nsol,'path':path[::-1]}
    return result


def check_valid_initial(start):
    if len(start)<9 or len(start)>9:
        print("The board must contain 9 elements only. Please enter a valid board state.")
        return 0
    check=set()
    for i in start:
        if i in check:
            print("The board cannot contain duplicate entries. Please enter a valid board state.")
            return 0
        check.add(i)
    checknum=sorted(start)
    if checknum!=[0,1,2,3,4,5,6,7,8]:
        print("The board must contain exactly the numbers 1 through 8, empty space represented with '0'. Please enter a valid board state.")
        return 0
    return 1


def get_initial():
    while True:
        while True:
            try:
                start=input("Enter the start state, with numbers seperated by commas: ")
                if start.lower()=='e':
                    return 'e'
                start=list(map(int, start.split(',')))
                break
            except:
                print("Invalid input. Please enter a valid board state.\n")
        if check_valid_initial(start):
            break
    return start


def print_result(result):
    #result={'nvisit':nvisit,'nsol':nsol,'path':path}
    print(f"Time taken to find the solution :{result['time'] * 1000:.3f} ms")
    print("No. of nodes visited :",result['nvisit'])
    print("No. of moves to reach the goal :",result['nsol'])
    print('\nSOLUTION : ')
    print('INITIAL STATE')
    print_board(result['path'][0])
    for move in range(1,len(result['path'])):
        print('MOVE',move)
        print_board(result['path'][move])
        print()
    print('-'*75)


def print_comparison(results):
    '''headers = ["METRIC", "BFS", "GBFS", "A*"]'''
    table = [
        ["METRIC", "BFS", "GBFS", "A*"],
        SEPARATING_LINE,
        ["Nodes Visited", results["BFS"]["nvisit"], results["GBFS"]["nvisit"], results["ASTAR"]["nvisit"]],
        ["Solution Moves",results["BFS"]["nsol"], results["GBFS"]["nsol"], results["ASTAR"]["nsol"]],
        ["Execution Time (ms)", f"{results['BFS']['time'] * 1000:.3f}", f"{results['GBFS']['time'] * 1000:.3f}", f"{results['ASTAR']['time'] * 1000:.3f}"]
    ]
    print("\nALGORITHM COMPARISON")
    print(tabulate(table, tablefmt="rounded_grid", colalign=("left", "center", "center", "center")))
    '''print(tabulate(table, headers=headers, tablefmt="rounded_grid", colalign=("left", "center", "center", "center")))'''


def solve_puzzle(start):
    goal=[1,2,3,4,5,6,7,8,0]
    inv=inversion(start)
    if inv%2!=0:
        return 0
    else:
        startt=time.perf_counter()
        BFS=bfs(start,goal)
        endt=time.perf_counter()
        BFS['time']=endt-startt

        startt=time.perf_counter()
        GBFS=bestfirst(start,goal)
        endt=time.perf_counter()
        GBFS['time']=endt-startt

        startt=time.perf_counter()
        ASTAR=astar(start,goal)
        endt=time.perf_counter()
        ASTAR['time']=endt-startt

        result={'BFS':BFS,'GBFS':GBFS,'ASTAR':ASTAR}
    return result


def about():
    print('='*75)
    print('''
ABOUT PROJECT
INTELLIGENT 8 PUZZLE ALGORITHM SOLVER
    -> ALGORITHMS USED - BFS, GBFS, A*
    -> ALGORITHMS COMPARED BY - SOLUTION MOVES LENGTH, NO. OF STATES EXPLORED, TIME TAKEN TO REACH SOLUTION

MADE BY
    - ME25B2008 D K KAVYA SRI
    - ME25B2012 MERCY MOL R
    - ME25B2014 VINNAMUDHAN S R
    - ME25B2016 MAHIMA R
''')
    print('='*75)


#main program
print("\nWelcome to Intelligent 8 puzzle solver !")
while True:
    mainmenu=False
    print("="*75)
    print("MAIN MENU")
    print('''    1. Solve a new puzzle\n    2. About Project\n    3. Exit
    ''')
    while True:
        try:
            ch=int(input("Enter a choice : "))
            if ch not in [1,2,3]:
                raise ValueError
            break
        except:
            print("Please enter a valid choice.\n")
    if ch==1:
        while True:
            print()
            print("="*75)
            print("SOLVE NEW PUZZLE")
            print("(Type 'E' to go back to main menu)\n")
            start=get_initial()
            if start=='e':
                print("Returning to main menu...\n")
                mainmenu=True
                break
            result=solve_puzzle(start)
            if result==0:
                print("This board state cannot be solved.")
                while True:
                    try:
                        ch=int(input("\t1. Enter a new start state.\n\t2. Exit to main menu.\n>>> Your Choice : "))
                        if ch not in [1,2]:
                            raise ValueError
                        break
                    except:
                        print("Please enter a valid choice.")
                if ch==1:
                    continue
                if ch==2:
                    break
            else:
                print("\nGoal Found!")
                while True:
                    while True:
                        print("\nEnter a choice\n\t1.View BFS Solution\n\t2.View GBFS Solution\n\t3.View A* Solution\n\t4.View Algorithm comparison results\n\t5.Copy result json to clipboard\n\t6.Enter a new start state\n\t7.Exit to main menu")
                        try:
                            ch=int(input(">>> Your choice : "))
                            if ch not in [1,2,3,4,5,6,7]:
                                raise ValueError
                            break
                        except:
                            print("Please enter a valid choice.")
                    if ch==1:
                        print()
                        print('-'*75)
                        print('BEST FIRST SEARCH RESULTS\n')
                        print_result(result['BFS'])
                    elif ch==2:
                        print()
                        print('-'*75)
                        print('GREEDY BEST FIRST SEARCH RESULTS\n')
                        print_result(result['GBFS'])
                    elif ch==3:
                        print()
                        print('-'*75)
                        print('A* SEARCH RESULTS\n')
                        print_result(result['ASTAR'])
                    elif ch==4:
                        print_comparison(result)
                    elif ch==5:
                        pyperclip.copy(json.dumps(result))
                        print("Result copied to clipboard in json format!")
                    elif ch==6:
                        mainmenu=False
                        break
                    elif ch==7:
                        print("Exiting to main menu...")
                        time.sleep(1)
                        mainmenu=True
                        break
            if mainmenu:
                mainmenu=False
                break

    if ch==3:
        print("Exiting the application...")
        time.sleep(2)
        sys.exit()

    if ch==2:
        about()
