// AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
// (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
// <!-- custom: Headless Ghidra script run by describe_exe_sites.py --strings. For each text given, it finds every place in the EXE's memory holding it as an ASCII or UTF-16 string, then every instruction referring to that place and its function, so an agent can go from a name the EXE uses, such as a Python callback, to the code that uses it.
// It searches the bytes rather than only Ghidra's defined strings, because the auto-analysis leaves some strings undefined. (Claude code Opus 5.5) -->
// @category AdvCiv-SAS
// <!-- custom: Ghidra's script, address, listing, memory and symbol APIs, plus java.io and java.nio for the request and output files, and List for the request's lines. (Claude code Opus 5.5) -->
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.Instruction;
import ghidra.program.model.mem.Memory;
import ghidra.program.model.symbol.Reference;
import java.io.PrintWriter;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.util.List;

public class FindStringRefs extends GhidraScript {
	@Override
	protected void run() throws Exception {
		String[] args = getScriptArgs();
		if (args.length < 2) {
			throw new IllegalArgumentException("arguments: <output txt> <request file, one text per line>");
		}
		// <!-- custom: The texts come in a UTF-8 file, one per line, so none passes through analyzeHeadless.bat's argument parser (Codex's review, GPT-6.2-Sol). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		List<String> texts = Files.readAllLines(Paths.get(args[1]), StandardCharsets.UTF_8);
		Memory memory = currentProgram.getMemory();
		try (PrintWriter out = new PrintWriter(Files.newBufferedWriter(Paths.get(args[0]), StandardCharsets.UTF_8))) {
			for (String text : texts) {
				if (text.isEmpty()) {
					continue;
				}
				out.println("=== \"" + text + "\"");
				// <!-- custom: The terminating zero is part of the pattern, so "getCustomMapOption" does not also match "getCustomMapOptionName"; a reference points at the string's first byte. (Claude code Opus 5.5) -->
				byte[] ascii = (text + "\0").getBytes(StandardCharsets.US_ASCII);
				byte[] wide = (text + "\0").getBytes(StandardCharsets.UTF_16LE);
				int found = 0;
				for (byte[] pattern : new byte[][] { ascii, wide }) {
					Address start = memory.getMinAddress();
					while (start != null) {
						Address hit = memory.findBytes(start, pattern, null, true, monitor);
						if (hit == null) {
							break;
						}
						found++;
						out.println("string at " + hit + (pattern == wide ? " (UTF-16)" : " (ASCII)"));
						for (Reference reference : getReferencesTo(hit)) {
							Address from = reference.getFromAddress();
							Function function = getFunctionContaining(from);
							Instruction instruction = getInstructionAt(from);
							out.println("  ref from " + from + "  " + (instruction == null ? "(data)" : instruction.toString()) + "  in " + (function == null ? "(no function)" : function.getName() + " @ " + function.getEntryPoint()));
						}
						start = hit.add(1);
					}
				}
				if (found == 0) {
					out.println("(not found)");
				}
			}
		}
	}
}
