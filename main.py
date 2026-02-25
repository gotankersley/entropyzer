from pyscript import window
from pyscript.ffi import to_js
from random import seed
from math import ceil, log2
from collections import Counter
from arithmetic_compressor import AECompressor #https://pypi.org/project/arithmetic-compressor/
from arithmetic_compressor.models import PPMModel, BinaryPPM, StaticModel, SimpleAdaptiveModel
from xn.seq import Seq, CHAR_CODES
from xn.lib.baselib import b2n, crystalBall
import xn.lib.mtf as mtf
import xn.lib.multiset as multiset
import xn.transforms.approx as approx
import xn.transforms.bwts as bwts
import xn.transforms.deltalib as deltaLib
import xn.transforms.near_entropic as nearEnt
import xn.transforms.nearer_entropic as nearerEnt
import xn.transforms.old_entropic as oldEnt
import xn.transforms.rle_esc_entropic as rleEscEnt
import xn.transforms.rle_rep_entropic as rleRepEnt
import xn.transforms.skewed_entropic as skewedEnt
import xn.transforms.swaplib as swaplib

	
def getCost(seq, model):	
	coder = AECompressor(model)
	coderData = ''.join(CHAR_CODES[x] for x in seq)	
	compressed = coder.compress(coderData)
	if menu.verifyTransform:
		decoded = coder.decompress(compressed, len(seq))
		decodedStr = ''.join(decoded)		
		assert decodedStr == coderData		
	return len(compressed)
	
def getEncoderCost(seqIn, encoderNode):
	encoderProps = encoderNode.properties
	encoderType = encoderNode.type
	
	#PPM
	if encoderType == 'encoder/ppm':
		k = encoderProps.k
		if encoderProps.isBinary: 
			if seqIn.maxSym != 2: raise Exception('Binary PPM must have Max Sym of 2')
			model = BinaryPPM(k=k)
			coder = AECompressor(model)
			compressed = coder.compress(seqIn.seq)
			if menu.verifyTransform:
				decoded = coder.decompress(compressed, len(seqIn))	
				assert decoded == seqIn.seq
			cost = len(compressed)
		else: 
			model = PPMModel(CHAR_CODES[:seqIn.maxSym], k=k)
			cost = getCost(seqIn.seq, model)
	#Static
	elif encoderType == 'encoder/static':	
		try: #See if variable is a float
			freqCurve = float(encoderProps.freq)
			maxSym = encoderProps.maxSym if encoderProps.maxSym > 0 else seqIn.maxSym
			freq = seqIn.getPresetFreqs(maxSym, freqCurve)			
		except ValueError: #List string
			freqStr = encoderProps.replace('[', '')
			freqStr = freq.replace(']', '')
			freqList = freq.split(',')
			freq = {}
			for i in range(len(freqList)):
				freq[CHAR_CODES[i]] = float(freqList[i])
				
		if encoderProps.isAdaptive:
			model = SimpleAdaptiveModel(freq)
		else: 
			model = StaticModel(freq)
		cost = getCost(seqIn.seq, model)
		
	#RLE
	elif encoderType == 'encoder/rle':
		maxSym = seqIn.maxSym if encoderProps.maxSym == 0 else encoderProps.maxSym
		if encoderProps.variant == 'Esc':
			rle = rleEscEnt.rle_esc_encode(seqIn, maxSym)
		elif encoderProps.variant == 'Rep':
			rle = rleRepEnt.rle_rep_encode(seqIn, maxSym)
			
		cost = len(rle)*ceil(log2(maxSym))
		
	else:
		raise Exception('Invalid Encoder type: ' + encoderType)			
		
	return cost
	
def getLinkedNodes(node, graphLinks, graphNodeById):
	targets = []
	links = node.outputs[0].links.to_py() if node.outputs[0].links else []				
	if len(links) > 0:				
		for linkId in links:	
			link = graphLinks[str(linkId)] if str(linkId) in graphLinks else graphLinks[int(linkId)]
			targetId = str(link.target_id)					
			targets.append(graphNodeById[targetId])
	return targets
	
def seqFromSeqNode(seqNode):
	#Get seq properties	
	seqProps = seqNode.properties
	seqType = seqNode.type
	#Random
	if seqType == 'sequence/random':
		seed(seqProps.seed)
		if seqProps.autoIncrement: 
			seqNode.widgets[0].value += 1
			seqProps.seed += 1		
		return Seq.fromRandom(seqProps.seqLen , seqProps.maxSym )
						
	#Text/CSV
	elif seqType == 'sequence/text':
		if not seqProps.isCsv:	#Text				
			baseSeq = Seq.fromStr(seqProps.text)								
		else: #CSV
			baseSeq = Seq()
			csvText = seqProps.text.replace('[','')
			csvText = csvText.replace(']','')
			items = csvText.split(',')					
			for item in items:
				baseSeq.seq.append(int(item))
				
		counterLen = len(Counter(baseSeq.seq).keys())
		if seqProps.maxSym == 0: baseSeq.maxSym = counterLen
		else:
			if seqProps.maxSym < counterLen:
				raise Exception('Sequence has more symbols than allowed by Max Sym.\r\nNote: Set Max Sym to zero to calculate automatically.');
			else: baseSeq.maxSym = seqProps.maxSym
			
		return baseSeq
	else:
		raise Exception('Invalid Seq Node type: ' + seqType)	
	
def getTransformedSeq(curSeq, curName, transNode):	
	transProps = transNode.properties
	transName = curName
	transType = transNode.type
	transCost = 0
	if transType == 'transform/approx':		
		transName += 'Approx+'
		transSeq = Seq()
		divisions = transProps.divisions
		transSeq.seq = approx.encode(curSeq, transProps.score, divisions)
		transSeq.maxSym = curSeq.maxSym
		
	elif transType == 'transform/bwts':
		transName += 'BWTS+'
		transSeq = Seq()
		transSeq.seq = bwts.seq_to_bwts(curSeq.seq)
		if transProps.addMtf: transSeq.seq = mtf.seq_to_mtf(transSeq.seq)
		transSeq.maxSym = curSeq.maxSym
		if menu.verifyTransform: #TODO
			if transProps.addMtf: bwts2 = mtf.mtf_to_seq(transSeq.seq)
			else: bwts2 = transSeq.seq
			seq2 = bwts.bwts_to_seq(bwts2)
			assert seq2 == curSeq.seq, 'TODO - BWTS decode error'
			
	elif transType == 'transform/delta':
		transName += 'Delta+'
		transSeq = Seq()
		transSeq.seq = deltaLib.deltaEncode(curSeq.seq)
		transSeq.maxSym = curSeq.maxSym
		if menu.verifyTransform:
			seq2 = deltaLib.deltaDecode(transSeq.seq)			
			assert seq2 == curSeq.seq
			
	elif transType == 'transform/mtf':
		transName += 'MTF+'
		transSeq = Seq()
		transSeq.seq = mtf.seq_to_mtf(curSeq.seq)
		transSeq.maxSym = curSeq.maxSym
		if menu.verifyTransform:
			seq2 = mtf.mtf_to_seq(transSeq.seq)
			assert seq2 == curSeq.seq
			
	elif transType == 'transform/swap':
		transName += 'Swap+'
		transSeq = Seq()		
		winSize = transProps.winSize
		totalSwaps = transProps.totalSwaps
		transSeq.seq = swaplib.encode(curSeq, totalSwaps, winSize)
		transSeq.maxSym = curSeq.maxSym
		
			
	elif transType == 'transform/entropic':
		entType = transProps.entType
		transName += entType + 'Ent+'
		curRank = b2n(curSeq.maxSym, curSeq.seq)		
		transSeq = Seq()
		argK = transProps.k
		transLen = len(curSeq)+argK
		if entType == 'Near':
			transSeq.seq = nearEnt.near_unrank(curRank, curSeq.maxSym, transLen)
			if menu.verifyTransform:
				rank2 = nearEnt.near_rank(transSeq.seq, curSeq.maxSym)
				assert curRank == rank2
				
		elif entType == 'Nearer':
			transSeq.seq = nearerEnt.nearer_unrank(curRank, curSeq.maxSym, transLen)
			if menu.verifyTransform:
				rank2 = nearerEnt.nearer_rank(transSeq.seq, curSeq.maxSym)
				assert curRank == rank2
				
		elif entType == 'Old':
			transSeq.seq = oldEnt.entropic_unrank(curRank, curSeq.maxSym, transLen)
			if menu.verifyTransform:
				rank2 = oldEnt.entropic_rank(transSeq.seq, curSeq.maxSym)
				assert curRank == rank2
		
		elif entType == 'RLE Esc':
			transSeq.seq = rleEscEnt.unrank_rle_esc(curRank, curSeq.maxSym, transLen)			
			if menu.verifyTransform:
				rank2 = rleEscEnt.rank_rle_esc(transSeq.seq, curSeq.maxSym, transLen)
				assert curRank == rank2
				
		elif entType == 'RLE Rep':
			transSeq.seq = rleRepEnt.unrank_rle_rep(curRank, curSeq.maxSym, transLen)			
			if menu.verifyTransform:
				rank2 = rleRepEnt.rank_rle_rep(transSeq.seq, curSeq.maxSym, transLen)
				assert curRank == rank2
				
		elif entType == 'Skewed':
			transSeq.seq = skewedEnt.unrank(curRank, curSeq.maxSym, transLen)
			if menu.verifyTransform:
				rank2 = skewedEnt.rank(transSeq.seq, curSeq.maxSym)
				assert curRank == rank2
				
		transSeq.maxSym = curSeq.maxSym		
		
	else:
		raise Exception('Invalid Transform Node type: ' + v)	
		
	if menu.printSeq: print('trans', transSeq)		
	return transSeq, transName, transCost
	
	
def processNodesRecur(seqIn, nameIn, node, graphLinks, graphNodeById, transformsOut):	 #Recursive	
	
	if node.type.startswith('encoder/'): #Anchor
		#Encoder
		encoderNode = node
		cost = getEncoderCost(seqIn, encoderNode)
		
		#Output transforms
		if showFreqs: tx, ty = seqIn.getFreqs()	
		else: tx, ty = seqIn.getXY()
		nameIn = nameIn[:-1]
		transformsOut.append({	
			'x':tx,
			'y':ty,
			'entropy':seqIn.getEntropy(),		
			'name':nameIn,
			'cost':cost
		})	
			
		
	elif node.type.startswith('transform/'):
		transNode = node
		transSeq, transName, transCost = getTransformedSeq(seqIn, nameIn, transNode)
		transTargets = getLinkedNodes(transNode, graphLinks, graphNodeById)
		if len(transTargets) == 0: #Leaf, so output
			
			if showFreqs: tx, ty = transSeq.getFreqs()
			else: tx, ty = transSeq.getXY()	
			transName = transName[:-1]
			transformsOut.append({	
				'x':tx,
				'y':ty,
				'entropy':transSeq.getEntropy(),		
				'name':transName,
			})	
			if transCost > 0: transformsOut[-1]['cost'] = transCost
		else: #Not a leaf, keep processing
			for target in transTargets:
				processNodesRecur(transSeq, transName, target, graphLinks, graphNodeById, transformsOut)
	#else: implicit anchor
					
	
def calculate(e):
	global menu, showFreqs
	menu = window.menu	
	showFreqs = True if int(menu.View) == window.MODE_FREQ else False
	
	graph = window.graph
	graphLinks = graph.links.to_py() if graph.links else []
	graphNodes = graph._nodes
	graphNodeById = graph._nodes_by_id.to_py() if graph._nodes_by_id else {}
	
	seqsOut = []
	transformsOut = []	
			
	#Start process flow with sequences
	try:
		for node in graphNodes:		
			if node.type.startswith('sequence/'):			
				seqNode = node				
				baseSeq = seqFromSeqNode(seqNode)
				if len(baseSeq) == 0: continue
				
				if showFreqs: sx, sy = baseSeq.getFreqs()
				else: sx, sy = baseSeq.getXY()
				
				seqsOut.append({
					'x': sx,
					'y': sy,
					'entropy': baseSeq.getEntropy(),	
					'bits': ceil(log2(baseSeq.maxSym**len(baseSeq))),
					'name': seqNode.title,
					'w' : baseSeq.maxSym,
					'h' : max(sy),
				})
				if menu.printSeq: print(baseSeq)
				
				#Get all the linked nodes		
				seqTargets = getLinkedNodes(seqNode, graphLinks, graphNodeById)
				for targetNode in seqTargets:
					if targetNode.type.startswith('encoder/ppm') or targetNode.type.startswith('encoder/static'): #Allow certain Seq->Encoder to render cost
						cost = getEncoderCost(baseSeq, targetNode)
						seqsOut[-1]['cost'] = cost
					else:
						processNodesRecur(baseSeq, '', targetNode, graphLinks, graphNodeById, transformsOut)		
			
					
	except Exception as e:
		window.alert(e)
		return					
			
		
	if len(seqsOut) > 0:	
		data = {		
			'seqs': seqsOut,
			'transforms' : transformsOut
		}
		window.renderDesmos(to_js(data))
	
	


