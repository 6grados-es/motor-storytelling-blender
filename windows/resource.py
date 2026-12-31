"""Lo justo de `resource` para que los jueces digan cuánto han tardado: en Windows, el tiempo de procesador de este programa."""
import os
from types import SimpleNamespace

RUSAGE_SELF, RUSAGE_CHILDREN = 0, -1


def getrusage(quien):
    t = os.times()
    return SimpleNamespace(ru_utime=t.user if quien == 0 else t.children_user, ru_stime=t.system if quien == 0 else t.children_system, ru_maxrss=0)
