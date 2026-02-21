#Bijective BWT (BWTS - for BWT "Scottified" by David Scott)
#https://en.wikipedia.org/wiki/Monoid_factorisation#Chen%E2%80%93Fox%E2%80%93Lyndon_theorem
#https://www.stringology.org/event/2009/psc09p07_presentation.pdf
from math import ceil
#from xn.lib.baselib import INVALID
#from xn.lib.mtf import seq_to_mtf, mtf_to_seq
#from ..lib.baselib import INVALID
#from ..lib.mtf import seq_to_mtf, mtf_to_seq
INVALID = -1
from functools import cmp_to_key #https://wiki.python.org/moin/HowTo/Sorting/

def digitCompare(a, b):
	for i in range(len(a)):
		if a[i] > b[i]: return 1
		elif a[i] < b[i]: return -1
		#else continue
	return 0
	
def matrixCompare(a, b):
	itemsA = a['row']
	itemsB = b['row']
	for i in range(len(itemsA)):
		if itemsA[i] > itemsB[i]: return 1
		elif itemsA[i] < itemsB[i]: return -1
		#else continue
	return 0
	


#https://en.wikipedia.org/wiki/Monoid_factorisation#Chen%E2%80%93Fox%E2%80%93Lyndon_theorem
def chen_fox_lyndon_factorization(s: list[int]) -> list[int]:
	"""Monoid factorisation using the Chen–Fox–Lyndon theorem.

	Args:
		s: a list of integers

	Returns:
		a list of integers
	"""
	n = len(s)
	factorization = []
	i = 0
	while i < n:
		j, k = i + 1, i
		while j < n and s[k] <= s[j]:
			if s[k] < s[j]:
				k = i
			else:
				k += 1
			j += 1
		while i <= k:
			factorization.append(s[i:i + j - k])
			i += j - k
	return factorization
	
	
def seq_to_bwts(seq): #Bijective Burrows-Wheeler Transform	
	#Note - experimental only.  For serious use, use a suffix array implementation
	seqLen = len(seq)
	#Example: Banana ->	 ([B], [AN], [AN], [A])
	lyndon = chen_fox_lyndon_factorization(seq)
	#print('Lyndon', lyndon)
	
	matrix = []
	for word in lyndon:	
		wordLen = len(word)
		repWord = (word * ceil(seqLen/wordLen))[:seqLen]
		matrix.append({'row':repWord, 'w':word[-1]})
		
		#Cicular rotations
		for w in range(1, wordLen): #Skip initial rotation
			rotWord = word[w:]+word[:w] #Circular rotatation
			
			#Repeat
			repWord = (rotWord * ceil(seqLen/wordLen))[:seqLen]
			matrix.append({'row':repWord, 'w':rotWord[-1]})	
	
	#Sort - Note we have to sort full matrix with repeated words
	matrix = sorted(matrix, key=cmp_to_key(matrixCompare))	
	
	
	#Get last element in lyndon word - Note, this is NOT just the last column of the matrix
	bwts = []
	for i in range(seqLen):
		bwts.append(matrix[i]['w'])
		#print(matrix[i]['row'])
	return bwts


def flatten(xss):
    return [x for xs in xss for x in xs]
	
def bwts_to_seq(bwts):
	#bwts = mtf_to_seq(bwts)
	#Note - this is an experimental implemention
	#Serious use should use this suffix array implementation instead
	seqLen = len(bwts)
	
	#Pivot
	last = []
	for b in bwts:
		last.append([b])		
			
	#Build the rows in reverse (clever trick - see docs for more info on how this actually works)
	rows = [[]]*seqLen	
	for s in range(seqLen): #Sequence iterations
		#print('Iteration:', s, rows)
		for r in range(seqLen): #Row iterations
			rows[r] = last[r] + rows[r]						
		rows = sorted(rows, key=cmp_to_key(digitCompare))
			
		
	seqWords = []
	for r in rows:
		#Check for longest repeated word
		lyndon = chen_fox_lyndon_factorization(r)
		#print('Row', r, 'lyndon', lyndon)
		maxLength = INVALID
		maxLengthIndex = INVALID
		w = 0
		for word in lyndon:
			wordLen = len(word)
			if wordLen > maxLength:
				maxLength = wordLen
				maxLengthIndex = w
			w += 1
			
		curWord = lyndon[maxLengthIndex]
		#Check to see if it's a rotation, if so, we can ignore it		
		isValid = True
		for c in range(len(curWord)):
			if curWord[c] != r[c]: #Rotation, so we can ignore
				isValid = False
				break 
				
			
		if isValid:	
			#print('Seq word found', curWord)
			seqWords.append(curWord)		
	seqWords.reverse()
	return flatten(seqWords)
	
		
	
#seq1 = ['B', 'A', 'N', 'A', 'N', 'A'] #Succeeds
#seq1 = [0, 0, 2, 1] #Fails
#print('Seq1', seq1)
#bwts = seq_to_bwts(seq1)
#s2 = bwts_to_seq(bwts)
#mtf = 'abc'#seq_to_mtf(bwts)
#print(bwts, s2)
