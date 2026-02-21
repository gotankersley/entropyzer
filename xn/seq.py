#https://docs.python.org/3/reference/datamodel.html
from collections import Counter
from random import randint, seed
from math import log2

CHAR_CODES = ['\x00', '\x01', '\x02', '\x03', '\x04', '\x05', '\x06', '\x07', '\x08', '\t', '\n', '\x0b', '\x0c', '\r', '\x0e', '\x0f', '\x10', '\x11', '\x12', '\x13', '\x14', '\x15', '\x16', '\x17', '\x18', '\x19', '\x1a', '\x1b', '\x1c', '\x1d', '\x1e', '\x1f', ' ', '!', '"', '#', '$', '%', '&', "'", '(', ')', '*', '+', ',', '-', '.', '/', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', ':', ';', '<', '=', '>', '?', '@', 'A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z', '[', '\\', ']', '^', '_', '`', 'a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm', 'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z', '{', '|', '}', '~', '\x7f', '\x80', '\x81', '\x82', '\x83', '\x84', '\x85', '\x86', '\x87', '\x88', '\x89', '\x8a', '\x8b', '\x8c', '\x8d', '\x8e', '\x8f', '\x90', '\x91', '\x92', '\x93', '\x94', '\x95', '\x96', '\x97', '\x98', '\x99', '\x9a', '\x9b', '\x9c', '\x9d', '\x9e', '\x9f', '\xa0', '¡', '¢', '£', '¤', '¥', '¦', '§', '¨', '©', 'ª', '«', '¬', '\xad', '®', '¯', '°', '±', '²', '³', '´', 'µ', '¶', '·', '¸', '¹', 'º', '»', '¼', '½', '¾', '¿', 'À', 'Á', 'Â', 'Ã', 'Ä', 'Å', 'Æ', 'Ç', 'È', 'É', 'Ê', 'Ë', 'Ì', 'Í', 'Î', 'Ï', 'Ð', 'Ñ', 'Ò', 'Ó', 'Ô', 'Õ', 'Ö', '×', 'Ø', 'Ù', 'Ú', 'Û', 'Ü', 'Ý', 'Þ', 'ß', 'à', 'á', 'â', 'ã', 'ä', 'å', 'æ', 'ç', 'è', 'é', 'ê', 'ë', 'ì', 'í', 'î', 'ï', 'ð', 'ñ', 'ò', 'ó', 'ô', 'õ', 'ö', '÷', 'ø', 'ù', 'ú', 'û', 'ü', 'ý', 'þ', 'ÿ']
CHAR_INDEXES = {'\x00': 0, '\x01': 1, '\x02': 2, '\x03': 3, '\x04': 4, '\x05': 5, '\x06': 6, '\x07': 7, '\x08': 8, '\t': 9, '\n': 10, '\x0b': 11, '\x0c': 12, '\r': 13, '\x0e': 14, '\x0f': 15, '\x10': 16, '\x11': 17, '\x12': 18, '\x13': 19, '\x14': 20, '\x15': 21, '\x16': 22, '\x17': 23, '\x18': 24, '\x19': 25, '\x1a': 26, '\x1b': 27, '\x1c': 28, '\x1d': 29, '\x1e': 30, '\x1f': 31, ' ': 32, '!': 33, '"': 34, '#': 35, '$': 36, '%': 37, '&': 38, "'": 39, '(': 40, ')': 41, '*': 42, '+': 43, ',': 44, '-': 45, '.': 46, '/': 47, '0': 48, '1': 49, '2': 50, '3': 51, '4': 52, '5': 53, '6': 54, '7': 55, '8': 56, '9': 57, ':': 58, ';': 59, '<': 60, '=': 61, '>': 62, '?': 63, '@': 64, 'A': 65, 'B': 66, 'C': 67, 'D': 68, 'E': 69, 'F': 70, 'G': 71, 'H': 72, 'I': 73, 'J': 74, 'K': 75, 'L': 76, 'M': 77, 'N': 78, 'O': 79, 'P': 80, 'Q': 81, 'R': 82, 'S': 83, 'T': 84, 'U': 85, 'V': 86, 'W': 87, 'X': 88, 'Y': 89, 'Z': 90, '[': 91, '\\': 92, ']': 93, '^': 94, '_': 95, '`': 96, 'a': 97, 'b': 98, 'c': 99, 'd': 100, 'e': 101, 'f': 102, 'g': 103, 'h': 104, 'i': 105, 'j': 106, 'k': 107, 'l': 108, 'm': 109, 'n': 110, 'o': 111, 'p': 112, 'q': 113, 'r': 114, 's': 115, 't': 116, 'u': 117, 'v': 118, 'w': 119, 'x': 120, 'y': 121, 'z': 122, '{': 123, '|': 124, '}': 125, '~': 126, '\x7f': 127, '\x80': 128, '\x81': 129, '\x82': 130, '\x83': 131, '\x84': 132, '\x85': 133, '\x86': 134, '\x87': 135, '\x88': 136, '\x89': 137, '\x8a': 138, '\x8b': 139, '\x8c': 140, '\x8d': 141, '\x8e': 142, '\x8f': 143, '\x90': 144, '\x91': 145, '\x92': 146, '\x93': 147, '\x94': 148, '\x95': 149, '\x96': 150, '\x97': 151, '\x98': 152, '\x99': 153, '\x9a': 154, '\x9b': 155, '\x9c': 156, '\x9d': 157, '\x9e': 158, '\x9f': 159, '\xa0': 160, '¡': 161, '¢': 162, '£': 163, '¤': 164, '¥': 165, '¦': 166, '§': 167, '¨': 168, '©': 169, 'ª': 170, '«': 171, '¬': 172, '\xad': 173, '®': 174, '¯': 175, '°': 176, '±': 177, '²': 178, '³': 179, '´': 180, 'µ': 181, '¶': 182, '·': 183, '¸': 184, '¹': 185, 'º': 186, '»': 187, '¼': 188, '½': 189, '¾': 190, '¿': 191, 'À': 192, 'Á': 193, 'Â': 194, 'Ã': 195, 'Ä': 196, 'Å': 197, 'Æ': 198, 'Ç': 199, 'È': 200, 'É': 201, 'Ê': 202, 'Ë': 203, 'Ì': 204, 'Í': 205, 'Î': 206, 'Ï': 207, 'Ð': 208, 'Ñ': 209, 'Ò': 210, 'Ó': 211, 'Ô': 212, 'Õ': 213, 'Ö': 214, '×': 215, 'Ø': 216, 'Ù': 217, 'Ú': 218, 'Û': 219, 'Ü': 220, 'Ý': 221, 'Þ': 222, 'ß': 223, 'à': 224, 'á': 225, 'â': 226, 'ã': 227, 'ä': 228, 'å': 229, 'æ': 230, 'ç': 231, 'è': 232, 'é': 233, 'ê': 234, 'ë': 235, 'ì': 236, 'í': 237, 'î': 238, 'ï': 239, 'ð': 240, 'ñ': 241, 'ò': 242, 'ó': 243, 'ô': 244, 'õ': 245, 'ö': 246, '÷': 247, 'ø': 248, 'ù': 249, 'ú': 250, 'û': 251, 'ü': 252, 'ý': 253, 'þ': 254, 'ÿ': 255}
#CHAR_CODES = ['0','1','2','3','4','5','6','7','8','9','A','B','C','D','E','F','G','H','I','J','K','L','M','N','O','P','Q','R','S','T','U','V','W','X','Y','Z','a','b','c','d','e','f','g','h','i','j','k','l','m','n','o','p','q','r','s','t','u','v','w','x','y','z','+','=']	
#CHAR_INDEXES={'0':0,'1':1,'2':2,'3':3,'4':4,'5':5,'6':6,'7':7,'8':8,'9':9,'A':10,'B':11,'C':12,'D':13,'E':14,'F':15,'G':16,'H':17,'I':18,'J':19,'K':20,'L':21,'M':22,'N':23,'O':24,'P':25,'Q':26,'R':27,'S':28,'T':29,'U':30,'V':31,'W':32,'X':33,'Y':34,'Z':35,'a':36,'b':37,'c':38,'d':39,'e':40,'f':41,'g':42,'h':43,'i':44,'j':45,'k':46,'l':47,'m':48,'n':49,'o':50,'p':51,'q':52,'r':53,'s':54,'t':55,'u':56,'v':57,'w':58,'x':59,'y':60,'z':61,'+':62,'=':63}
#PRESET_FREQ = {'0': 0.2525310162925609, '1': 0.1893982622194207, '2': 0.14204869666456552, '3': 0.10653652249842414, '4': 0.0799023918738181, '5': 0.059926793905363575, '6': 0.04494509542902268, '7': 0.033708821571767016, '8': 0.02528161617882526, '9': 0.018961212134118943, 'A': 0.01422090910058921, 'B': 0.010665681825441906, 'C': 0.00799926136908143, 'D': 0.005999446026811072, 'E': 0.0044995845201083046, 'F': 0.003374688390081228}

class Seq():
	def __init__(self):
		self.seq = []
		self.maxSym = 0		
	
	@staticmethod
	def fromList(listSeq, maxSym=0):
		newSeq = Seq()
		if maxSym <= 0: #Figure out the maxSym
			counter = Counter(listSeq)
			newSeq.seq = listSeq[:]
			newSeq.maxSym = len(counter.keys())
		else:
			newSeq.maxSym = maxSym
			newSeq.seq = listSeq[:]
		return newSeq
	
	@staticmethod	
	def fromStr(strSeq):
		newSeq = Seq()		
		symCount = {}
		symIds = {}
		symId = 0
		for s in strSeq:
			if s not in symCount: 
				symCount[s] = 1
				symIds[s] = symId
				newSeq.seq.append(symId)
				symId += 1
			else: 
				symCount[s] += 1
				newSeq.seq.append(symIds[s])		
		return newSeq
		
	@staticmethod
	def fromRandom(seqLen, maxSym):
		newSeq = Seq()
		newSeq.maxSym = maxSym
		s = []
		for i in range(seqLen):
			s.append(randint(0, maxSym-1))
		newSeq.seq = s
		return newSeq
		
	def clone(self):
		newSeq = Seq()
		newSeq.seq = self.seq[:]
		newSeq.maxSym = self.maxSym
		return newSeq
		
	def __getitem__(self, key):
		return self.seq[key]
	
	def __setitem__(self, key, value):
		self.seq[key] = value
	
	def __repr__(self): # to string
		return 'Sequence({})'.format(self.seq)
		
	def __len__(self):
		return len(self.seq)
		
	def getEntropy(self):
		N = len(self.seq)
		if N == 0: return 0
		counts = Counter(self.seq)
		total_bits = 0
		for k in counts:
			count = counts[k]
			if count > 0:
				p = count / N
				total_bits += count * log2(p)
		return round(-total_bits, 2) 
	
	def getFreqs(self):
		freqsX = [0] * self.maxSym
		freqsY = [0] * self.maxSym
		for i in range(0, self.maxSym):
			freqsX[i] = i
			
		for s in self.seq:			
			freqsY[s] += 1
		return freqsX, freqsY
		
	def getXY(self):
		seqLen = len(self.seq)
		xs = [0]*seqLen
		ys = [0]*seqLen
		
		for i in range(0, seqLen):			
			xs[i] = i
			ys[i] = self.seq[i]
			
		return xs, ys
		
	def getExactFreqs(self):
		probs = {}
		counter = Counter(self.seq)
		total = len(self.seq)
		uniformDist = 1/self.maxSym
		for k in counter.keys():
			probs[CHAR_CODES[k]] = counter[k]/total #Exact
			#probs[CHAR_CODES[k]] = uniformDist #Uniform
		return probs
	
	def getPresetFreqs(self, maxSym, decay_factor=0.75):
		IDEAL_PROBS = []
		total_weight = 0
		probs = {}
		for i in range(maxSym):
			weight = decay_factor ** i
			IDEAL_PROBS.append(weight)
			total_weight += weight
			
		for i in range(maxSym):
			key = CHAR_CODES[i]
			probs[key] = (IDEAL_PROBS[i] / total_weight)		
		return probs