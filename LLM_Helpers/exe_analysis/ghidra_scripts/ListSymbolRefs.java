// AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
// (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
// <!-- custom: Headless Ghidra script run by describe_exe_sites.py --symbols. For each name given, such as CvInitCore::setGameSpeed, it lists every symbol whose qualified name contains it, imported DLL functions included, and every instruction referring to each, with its function.
// Why: the EXE reaches the DLL's exports through its import table, whose names are not byte strings in the loaded image, so FindStringRefs.java found no "CvInitCore" while Ghidra's decompile showed CvInitCore calls (2026-12-02, looking for the Staging Room's settings sender). (Claude code Opus 5.5) -->
// @category AdvCiv-SAS
// <!-- custom: Ghidra's script, address, listing and symbol APIs, plus java.io and java.nio for the request and output files, and List for the request's lines. (Claude code Opus 5.5) -->
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.Instruction;
import ghidra.program.model.symbol.Reference;
import ghidra.program.model.symbol.Symbol;
import ghidra.program.model.symbol.SymbolIterator;
import java.io.PrintWriter;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.util.List;

public class ListSymbolRefs extends GhidraScript {
	@Override
	protected void run() throws Exception {
		String[] args = getScriptArgs();
		if (args.length < 2) {
			throw new IllegalArgumentException("arguments: <output txt> <request file, one name per line>");
		}
		List<String> names = Files.readAllLines(Paths.get(args[1]), StandardCharsets.UTF_8);
		try (PrintWriter out = new PrintWriter(Files.newBufferedWriter(Paths.get(args[0]), StandardCharsets.UTF_8))) {
			for (String line : names) {
				String name = line.trim();
				if (name.isEmpty()) {
					continue;
				}
				out.println("=== " + name);
				int found = 0;
				SymbolIterator symbols = currentProgram.getSymbolTable().getAllSymbols(true);
				while (symbols.hasNext()) {
					Symbol symbol = symbols.next();
					String qualified = symbol.getName(true);
					if (!qualified.contains(name)) {
						continue;
					}
					found++;
					out.println("symbol " + qualified + " at " + symbol.getAddress() + (symbol.isExternal() ? " (imported)" : ""));
					int count = 0;
					for (Reference reference : getReferencesTo(symbol.getAddress())) {
						count++;
						Address from = reference.getFromAddress();
						Function function = getFunctionContaining(from);
						Instruction instruction = getInstructionAt(from);
						out.println("  " + from + "  " + reference.getReferenceType() + "  " + (instruction == null ? "(data)" : instruction.toString()) + "  in " + (function == null ? "(no function)" : function.getName() + " @ " + function.getEntryPoint()));
					}
					if (count == 0) {
						out.println("  (no references)");
					}
				}
				if (found == 0) {
					out.println("(no symbol)");
				}
			}
		}
	}
}
