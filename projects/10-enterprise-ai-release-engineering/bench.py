import platform, resource, statistics, tempfile
from engine import dataset, manifest, compare, decide, digest, time, sqlite3, json


def measure(n):
    data = dataset(n=n)
    m = manifest('D',data)
    clock = time.perf_counter
    samples = []
    with tempfile.TemporaryDirectory() as folder:
        db = sqlite3.connect(folder+'/bench')
        db.execute('create table runs(payload text)')
        start = clock()
        if digest(data)!=m['hash']:
            raise ValueError
        a = clock()
        rows = compare(data,m,samples)
        b = clock()
        result = decide(data,m,rows)
        c = clock()
        with db:
            db.execute('insert into runs values(?)',(json.dumps([rows,result]),))
        d = clock()
        db.close()
    samples.sort()
    return [n,round(n/(b-a)),*[round(samples[int(n*q)],2) for q in (.5,.95,.99)],
            resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            *[round(1000*x,2) for x in (a-start,c-b,d-c)]]


print('# Local paired benchmark\n',platform.system(),platform.release(),platform.machine(),platform.python_version())
print('\nD / seed 42. Warmup 500. Three sequential trials per size. Pair loop includes timer and list overhead. Percentiles use sorted microseconds at floor(n × q). RSS is cumulative process high water in bytes on macOS. Hash checks serialized content. Decision includes repeated integrity check. Write includes JSON and SQLite disk commit. No model inference.\n')
measure(500)
print('|Pairs|Pairs/s|p50 µs|p95|p99|RSS|Hash ms|Decision ms|Write ms|\n|---|---|---|---|---|---|---|---|---|')
for size in (1000,10000,100000):
    for _ in range(3):
        print('|',' | '.join(map(str,measure(size))),'|')
