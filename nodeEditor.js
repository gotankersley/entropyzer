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
	this.addWidget("combo","Score", "Entropy", { values:["Entropy","PPM","CrystalBall","ExpCurve", "Sum"], property:"score"} );	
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
	this.addWidget("combo","Algorithm", "Near", function(e) { 
		nodeSelf.title = 'Transform - ' + e + ' Entropic'
	}, { values:["Near","Nearer","Old","Skewed"], property:"entType"} );	
	this.kWidget = this.addWidget("number", "K shaping", 0, {property: 'k', min:0, step:10, precision:0});
	this.addInput("seq in", "seq");
	this.addOutput("seq out", "seq");
		
	this.mode = LiteGraph.NEVER;	
}
entropicTransform.color = nodeColors.pale_blue.color;
entropicTransform.bgcolor = nodeColors.pale_blue.bgcolor;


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
	this.properties = { isAdaptive:false, freq: '0.75'};	
	this.isAdaptive = this.addWidget("toggle", "Adaptive", false, {property: 'isAdaptive', });		
	this.textWidget = this.addWidget("text","Freq", '0.75', { property: 'freq'} );
	this.mode = LiteGraph.NEVER;	
}
staticEncoder.color = nodeColors.red.color;
staticEncoder.bgcolor = nodeColors.red.bgcolor;

function alchemyEncoder() {
	this.title = "Encoder - Alchemy";
	this.addInput("seq in", "seq");	
	//this.properties = { };			
	this.mode = LiteGraph.NEVER;	
}
alchemyEncoder.color = nodeColors.red.color;
alchemyEncoder.bgcolor = nodeColors.red.bgcolor;

LiteGraph.registerNodeType("sequence/random", randomSequence);
LiteGraph.registerNodeType("sequence/text", textSequence);
LiteGraph.registerNodeType("transform/approx", approxTransform);
LiteGraph.registerNodeType("transform/bwts", bwtsTransform);
LiteGraph.registerNodeType("transform/delta", deltaTransform);
LiteGraph.registerNodeType("transform/entropic", entropicTransform);
LiteGraph.registerNodeType("transform/mtf", mtfTransform);
LiteGraph.registerNodeType("encoder/ppm", ppmEncoder);
LiteGraph.registerNodeType("encoder/static", staticEncoder);
//LiteGraph.registerNodeType("encoder/alchemy", alchemyEncoder);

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