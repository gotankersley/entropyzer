from math import floor, log2

def deltaEncode(vals):
	deltas = [vals[0]]
	for i in range(1, len(vals)):
		deltas.append(vals[i] - vals[i-1] )
	return deltas
    
def deltaDecode(deltas):
	vals = [deltas[0]]    
	for i in range(1, len(deltas)):
		vals.append(deltas[i] + vals[i-1] )
	return vals
