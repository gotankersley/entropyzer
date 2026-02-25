# Rank the number of ways to swap 2 elements given a set of N elements
# Total count = n(n-1)/2

def count_total(n):
	return (n*(n-1))//2


#def rank_swap(swp, n):
#	startPos, endPos = swp
#	assert 0 <= startPos < endPos < n
#
#	rank = 0
#	for k in range(startPos):
#		rank += n - k - 1
#
#	rank += endPos - startPos - 1
#	return rank

def rank_swap(swp, n):
	i, j = swp
	assert 0 <= i < j < n
	
	rows_before = i*(2*n - i - 1)//2
	offset = j - i - 1
	return rows_before + offset
	

def unrank_swap(rank, n):
	assert 0 <= rank < count_total(n)
	
	startPos = 0
	
	while True:
		row_size = n - startPos - 1
		if rank < row_size:
			endPos = startPos + 1 + rank
			return (startPos, endPos)
		rank -= row_size
		startPos += 1


def encode(seq, totalSwaps, winSize):	
	seqLen = len(seq)
	fx, fy = seq.getFreqs()
	
	avail = count_total(winSize)
	x = 0
	bestScore = 0
	bestSym1 = -1
	bestSym2 = -1
	bestA = -1
	controls = []
	for t in range(totalSwaps):
		
		for a in range(avail):
			swapStart, swapEnd = unrank_swap(a, winSize)
			sym1 = x + swapStart
			sym2 = x + swapEnd 			
			score = abs(fy[sym1]-fy[sym2])
			if score > bestScore:
				bestScore = score
				bestSym1 = sym1
				bestSym2 = sym2
				bestA = a
		seq.seq = [bestSym2 if x == bestSym1 else bestSym1 if x == bestSym2 else x for x in seq.seq]	
		controls.append(bestA)
		x += winSize
	seq.seq += controls
	return seq.seq
