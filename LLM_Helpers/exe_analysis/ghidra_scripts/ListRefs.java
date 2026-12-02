// AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
// (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
// <!-- custom: Headless Ghidra script run by describe_exe_sites.py --refs. For each address given, such as a global variable, it lists every instruction referring to it, whether it reads or writes it, and its function, so an agent can find every place that sets a value, as for the Simple Game's option page (KI#106). (Claude code Opus 5.5) -->
// @category AdvCiv-SAS
// <!-- custom: Ghidra's script, address, listing and symbol APIs, plus java.io and java.nio for the request and output files, and List for the request's lines. (Claude code Opus 5.5) -->
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.Instruction;
import ghidra.program.model.symbol.Reference;
import java.io.PrintWriter;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.util.List;

public class ListRefs extends GhidraScript {
	@Override
	protected void run() throws Exception {
		String[] args = getScriptArgs();
		if (args.length < 2) {
			throw new IllegalArgumentException("arguments: <output txt> <request file, one address per line>");
		}
		// <!-- custom: The addresses come in a file, one per line, as FindStringRefs.java's texts do. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		List<String> addresses = Files.readAllLines(Paths.get(args[1]), StandardCharsets.UTF_8);
		try (PrintWriter out = new PrintWriter(Files.newBufferedWriter(Paths.get(args[0]), StandardCharsets.UTF_8))) {
			for (String line : addresses) {
				if (line.trim().isEmpty()) {
					continue;
				}
				Address target = toAddr(line.trim());
				// <!-- custom: toAddr returns null for text that is not an address, which first printed "=== null" with no references, read as an address nothing refers to. (Claude code Opus 5.5) -->
				if (target == null) {
					out.println("=== " + line.trim());
					out.println("(not an address)");
					continue;
				}
				out.println("=== " + target);
				int count = 0;
				for (Reference reference : getReferencesTo(target)) {
					count++;
					Address from = reference.getFromAddress();
					Function function = getFunctionContaining(from);
					Instruction instruction = getInstructionAt(from);
					out.println(from + "  " + reference.getReferenceType() + "  " + (instruction == null ? "(data)" : instruction.toString()) + "  in " + (function == null ? "(no function)" : function.getName() + " @ " + function.getEntryPoint()));
				}
				if (count == 0) {
					out.println("(no references)");
				}
			}
		}
	}
}
