var graph = new LGraph();

var canvas = new LGraphCanvas("#lgCanvas", graph);
canvas.resize(); 
LiteGraph.clearRegisteredTypes();

var nodeColors = LGraphCanvas.node_colors;

//Sequence Nodes
function randomSequence() {
	this.title = "Sequence - Random";
	this.addOutput("seq out", "seq");
	this.properties = { seed: 42, maxSym:4, seqLen:4, autoIncrement:true };
	
	this.seedWidget = this.addWidget("number","Seed", 42, { property: 'seed', step: 10, precision:0} );
	this.autoIncWidget = this.addWidget("toggle", "Auto Increment", true, {property: 'autoIncrement', });
	this.maxSym = this.addWidget("number", "Max Sym", 4, {property: 'maxSym', min:1, step:10, precision:0});
	this.seqLen = this.addWidget("number", "Seq Len", 4, {property: 'seqLen', min:1, step:10, precision:0});
	
	this.mode = LiteGraph.NEVER;	
}
randomSequence.color = nodeColors.green.color;
randomSequence.bgcolor = nodeColors.green.bgcolor;

/*
function multiRandomSequence() {
	this.title = "Sequence - Multi Random";
	this.addOutput("seq out", "seq");
	this.properties = { count:1, aggregate: 'Avg', seed: 42, maxSym:4, seqLen:4, autoIncrement:true };
	
	this.countWidget = this.addWidget("number","Count", 1, { property: 'count', step: 10, precision:0} );
	this.addWidget("combo","Aggregate", "Avg", { values:["Avg","Max","Min"], property:"aggregate"} );	
	this.seedWidget = this.addWidget("number","Seed", 42, { property: 'seed', step: 10, precision:0} );
	this.autoIncWidget = this.addWidget("toggle", "Auto Increment", true, {property: 'autoIncrement', });
	this.maxSym = this.addWidget("number", "Max Sym", 4, {property: 'maxSym', min:1, step:10, precision:0});
	this.seqLen = this.addWidget("number", "Seq Len", 4, {property: 'seqLen', min:1, step:10, precision:0});
	
	this.mode = LiteGraph.NEVER;	
}
multiRandomSequence.color = nodeColors.green.color;
multiRandomSequence.bgcolor = nodeColors.green.bgcolor;
*/

function textSequence() {
	this.title = "Sequence - Text";
	this.addOutput("seq out", "seq");
	this.properties = { text: '', maxSym:0, isCsv:false };
	this.textWidget = this.addWidget("text","Text", '', { property: 'text'} );
	this.autoIncWidget = this.addWidget("toggle", "CSV", false, {property: 'isCsv', });	
	this.maxSym = this.addWidget("number", "Max Sym", 0, {property: 'maxSym', min:0, step:10, precision:0});
	
	this.mode = LiteGraph.NEVER;
	
}
textSequence.color = nodeColors.green.color;
textSequence.bgcolor = nodeColors.green.bgcolor;



//Transform Nodes
function approxTransform() {
	this.title = "Transform - Approx";
	this.addInput("seq in", "seq");
	this.properties = { score: 'Entropy', divisions:0};	
	this.addWidget("combo","Score", "Entropy", { values:["Entropy","PPM","Crystal Ball","Exp Curve", "RLE Esc", "RLE Rep", "Sum"], property:"score"} );	
	this.divisionsWidget = this.addWidget("number", "Divisions", 0, {property: 'divisions', min:0, step:10, precision:0});
	this.addOutput("seq out", "seq");		
	this.mode = LiteGraph.NEVER;	
}
approxTransform.color = nodeColors.pale_blue.color;
approxTransform.bgcolor = nodeColors.pale_blue.bgcolor;

function bwtsTransform() {
	this.title = "Transform - BWTS";
	this.properties = { addMtf: '', };	
	this.mtf = this.addWidget("toggle", "MTF", false, {property: 'addMtf', });		
	this.addInput("seq in", "seq");
	this.addOutput("seq out", "seq");
		
	this.mode = LiteGraph.NEVER;	
}
bwtsTransform.color = nodeColors.pale_blue.color;
bwtsTransform.bgcolor = nodeColors.pale_blue.bgcolor;

function deltaTransform() {
	this.title = "Transform - Delta";	
	this.addInput("seq in", "seq");
	this.addOutput("seq out", "seq");		
	this.mode = LiteGraph.NEVER;	
}
deltaTransform.color = nodeColors.pale_blue.color;
deltaTransform.bgcolor = nodeColors.pale_blue.bgcolor;

function mtfTransform() {
	this.title = "Transform - MTF";	
	this.addInput("seq in", "seq");
	this.addOutput("seq out", "seq");		
	this.mode = LiteGraph.NEVER;	
}
mtfTransform.color = nodeColors.pale_blue.color;
mtfTransform.bgcolor = nodeColors.pale_blue.bgcolor;

function entropicTransform() {
	this.title = "Transform - Near Entropic";
	this.properties = { entType: 'Near', k: 0};	
	var nodeSelf = this;
	this.addWidget("combo","Type", "Near", function(e) { 
		nodeSelf.title = 'Transform - ' + e + ' Entropic'
	}, { values:["Near","Nearer","Old","RLE Esc", "RLE Rep", "Skewed"], property:"entType"} );	
	this.kWidget = this.addWidget("number", "K shaping", 0, {property: 'k', min:0, step:10, precision:0});
	this.addInput("seq in", "seq");
	this.addOutput("seq out", "seq");
		
	this.mode = LiteGraph.NEVER;	
}
entropicTransform.color = nodeColors.pale_blue.color;
entropicTransform.bgcolor = nodeColors.pale_blue.bgcolor;

function swapTransform() {
	this.title = "Transform - Swap";	
	this.addInput("seq in", "seq");
	this.properties = { winSize:6, totalSwaps:2};		
	this.totalSwaps = this.addWidget("number", "Total Swaps", 2, {property: 'totalSwaps', min:1, step:10, precision:0});	
	this.winSize = this.addWidget("number", "Window", 6, {property: 'winSize', min:1, step:10, precision:0});	
	this.addOutput("seq out", "seq");		
	this.mode = LiteGraph.NEVER;	
}
swapTransform.color = nodeColors.pale_blue.color;
swapTransform.bgcolor = nodeColors.pale_blue.bgcolor;


//Encoder Nodes
function ppmEncoder() {
	this.title = "Encoder - PPM";
	this.addInput("seq in", "seq");	
	this.properties = { isBinary: false, k:3};	
	this.binaryPPM = this.addWidget("toggle", "Binary", false, {property: 'isBinary', });		
	this.k = this.addWidget("number", "Context", 3, {property: 'k', min:1, step:10, precision:0});	
	this.mode = LiteGraph.NEVER;	
}
ppmEncoder.color = nodeColors.red.color;
ppmEncoder.bgcolor = nodeColors.red.bgcolor;

function staticEncoder() {
	this.title = "Encoder - Static";
	this.addInput("seq in", "seq");	
	this.properties = { isAdaptive:false, freq: '0.75', maxSym:0};	
	this.isAdaptive = this.addWidget("toggle", "Adaptive", false, {property: 'isAdaptive', });		
	this.textWidget = this.addWidget("text","Freq", '0.75', { property: 'freq'} );
	this.maxSym = this.addWidget("number", "Max Sym", 0, {property: 'maxSym', min:1, step:10, precision:0});	
	this.mode = LiteGraph.NEVER;	
}
staticEncoder.color = nodeColors.red.color;
staticEncoder.bgcolor = nodeColors.red.bgcolor;

function rleEncoder() {
	this.title = "Encoder - RLE Rep";
	this.addInput("seq in", "seq");	
	this.properties = { maxSym:0, variant:'Rep'};	
	var nodeSelf = this;
	this.addWidget("combo","Variant", "Rep", function(e) { 
		nodeSelf.title = 'Encoder - RLE ' + e;
	}, { values:["Esc", "Rep"], property:"variant"} );	
	this.textWidget = this.addWidget("number","Max Sym", 0, { property: 'maxSym'} );
	this.mode = LiteGraph.NEVER;	
}
rleEncoder.color = nodeColors.red.color;
rleEncoder.bgcolor = nodeColors.red.bgcolor;



LiteGraph.registerNodeType("sequence/random", randomSequence);
//LiteGraph.registerNodeType("sequence/multiRandom", multiRandomSequence);
LiteGraph.registerNodeType("sequence/text", textSequence);
LiteGraph.registerNodeType("transform/approx", approxTransform);
LiteGraph.registerNodeType("transform/bwts", bwtsTransform);
LiteGraph.registerNodeType("transform/delta", deltaTransform);
LiteGraph.registerNodeType("transform/entropic", entropicTransform);
LiteGraph.registerNodeType("transform/mtf", mtfTransform);
LiteGraph.registerNodeType("transform/swap", swapTransform);
LiteGraph.registerNodeType("encoder/ppm", ppmEncoder);
LiteGraph.registerNodeType("encoder/static", staticEncoder);
LiteGraph.registerNodeType("encoder/rle", rleEncoder);

//Initial
if (window.location.hash == '') {
	var initSeq = LiteGraph.createNode("sequence/random");
	initSeq.pos = [200,100];
	graph.add(initSeq);
}
else if (window.tmpGraphData) {
	graph.clear();	
	graph.configure(window.tmpGraphData);
	delete window.tmpGraphData;
}


graph.start()
window.graph = graph;