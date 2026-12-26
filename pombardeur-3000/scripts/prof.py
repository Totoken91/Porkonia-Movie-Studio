import cProfile,pstats,sys,time
sys.argv=['expo.py','coupe']; p=cProfile.Profile(); p.enable()
try: exec(open('expo.py').read())
finally: p.disable(); pstats.Stats(p).sort_stats('tottime').print_stats(14)
