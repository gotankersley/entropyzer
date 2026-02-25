from math import log2, ceil
from random import randint, seed
from ..seq import Seq, CHAR_CODES
from ..lib.baselib import I, crystalBall
from ..transforms.rle_esc_entropic import rle_esc_encode
from ..transforms.rle_rep_entropic import rle_rep_encode
from arithmetic_compressor import AECompressor
from arithmetic_compressor.models import PPMModel, StaticModel, SimpleAdaptiveModel

INFINITY = 1000000
SCORE_ENT = 'Entropy'
SCORE_CB = 'Crystal Ball'
SCORE_PPM = 'PPM'
SCORE_EXP = 'Exp Curve'
SCORE_RLE_ESC = 'RLE Esc'
SCORE_RLE_REP = 'RLE Rep'
SCORE_SUM = 'Sum'

def getRandSeq(id, seqLen, maxSym):
	seed(id)
	seq = []
	for i in range(seqLen):
		seq.append(randint(0, maxSym-1))	
	return seq

def approx(seq, trans, maxSym, scoreFn, indexOffset=0):
	seqLen = len(seq)
	
	if scoreFn == SCORE_EXP:		
		freq = seq.getPresetFreqs(seq.maxSym, 0.90)
	
	bestSeq = []
	bestCost = INFINITY
	for a in range(0, maxSym):	
		symSum = 0
		newSeq = []				
		for i in range(seqLen):	
			#fn = (seq[i] ^ trans[a+i])
			fn = (seq[i] + trans[a+i+indexOffset])%maxSym
			symSum += fn
			newSeq.append(fn)
		newSeq.append(a)
		symSum += a			

		if scoreFn == SCORE_ENT:
			cost = I(newSeq)	
		elif scoreFn == SCORE_PPM:
			model = PPMModel(CHAR_CODES[:maxSym], k=2)	
			coder = AECompressor(model)
			data = ''.join(CHAR_CODES[x] for x in newSeq)	
			cost = len(coder.compress(data)	)
		elif scoreFn == SCORE_CB:
			cost = crystalBall(newSeq)
		elif scoreFn == SCORE_EXP:
			model = StaticModel(freq)
			#model = SimpleAdaptiveModel(freq)
			coder = AECompressor(model)
			data = ''.join(CHAR_CODES[x] for x in newSeq)	
			cost = len(coder.compress(data)	)
		elif scoreFn == SCORE_RLE_ESC:
			rle = rle_esc_encode(newSeq, maxSym)			
			cost = len(rle)*ceil(log2(maxSym))			
		elif scoreFn == SCORE_RLE_REP:
			rle = rle_rep_encode(newSeq, maxSym)			
			cost = len(rle)*ceil(log2(maxSym))			
		elif scoreFn == SCORE_SUM:
			cost = symSum				
		
		else:
			cost = I(newSeq)
			
		if cost < bestCost:
			bestCost = cost
			bestSeq = newSeq
	
	return bestSeq



def encode(seq, scoreFn, divisions=0):
	maxSym = seq.maxSym
	seqLen = len(seq)
	rndTrans = getRandSeq(seq[0]*seq[-1], seqLen+maxSym, maxSym)
	if divisions == 0:
		bestSeq = approx(seq, rndTrans, maxSym, scoreFn)
		return bestSeq
	else:
		#Divide into chunks	
		chunkSize = seqLen//divisions
		newSeq = []
		for startPos in range(0, seqLen, chunkSize):
			endPos = min(seqLen, startPos+chunkSize)
			chunk = seq[startPos:endPos]			
			newSeq += approx(chunk, rndTrans, maxSym, scoreFn, startPos)
		return newSeq
	
	
	
		
		