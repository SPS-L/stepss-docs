// @ts-check
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';
import fortranFreeForm from '@shikijs/langs/fortran-free-form';

// https://astro.build/config
export default defineConfig({
	site: 'https://stepss.sps-lab.org',
	base: '/',
	// The block library used to be one 2300-line page at /developer/codegen-library/;
	// it is now one page per block category under /developer/codegen-blocks/.
	redirects: {
		'/developer/codegen-library': '/developer/codegen-blocks/',
		// The injectors page was split by family; test systems and notebooks link to the old URL.
		'/models/custom-injectors': '/models/injectors/',
		// The exciter and governor pages were split by family in the same way.
		'/models/ieee-exciters': '/models/exciters/',
		'/models/custom-exciters': '/models/exciters/',
		'/models/ieee-governors': '/models/governors/',
		// The IEEE pages were split again by family when the IEEE Std 421.5-2016 models arrived.
		'/models/exciters/ieee-ac-dc': '/models/exciters/ieee-ac/',
		'/models/governors/ieee': '/models/governors/',
		'/models/custom-governors': '/models/governors/',
		// The four plant governors were removed in RAMSES 4.00.
		'/models/governors/plant': '/resources/migrating-4-00/',
		// The Python overview was merged into the section's introduction.
		'/python/overview': '/python/',
	},
	markdown: {
		remarkPlugins: [remarkMath],
		rehypePlugins: [rehypeKatex],
	},
	integrations: [
		starlight({
			title: 'STEPSS',
			expressiveCode: {
				shiki: {
					langs: [fortranFreeForm],
				},
			},
			description: 'Static and Transient Electric Power Systems Simulation, Documentation',
			logo: {
				light: './src/assets/icon-light.svg',
				dark: './src/assets/icon-dark.svg',
				replacesTitle: false,
			},
			// SocialIcons is overridden to put the documented STEPSS version beside the icons.
			components: {
				SocialIcons: './src/components/SocialIcons.astro',
			},
			social: [
				{ icon: 'github', label: 'GitHub', href: 'https://github.com/SPS-L/stepss-docs' },
				{ icon: 'email', label: 'Contact (stepss@sps-lab.org)', href: 'mailto:stepss@sps-lab.org' },
			],
			editLink: {
				baseUrl: 'https://github.com/SPS-L/stepss-docs/edit/main/',
			},
			customCss: [
				'@fontsource/inter/400.css',
				'@fontsource/inter/600.css',
				'@fontsource/jetbrains-mono/400.css',
				'./src/styles/custom.css',
				'katex/dist/katex.min.css',
			],
			head: [
				{
					tag: 'meta',
					attrs: {
						name: 'keywords',
						content: 'power systems, simulation, RAMSES, stepss, dynamic simulation, STEPSS',
					},
				},
			],
			sidebar: [
				{
					label: 'Getting Started',
					items: [
						{ label: 'Overview',     slug: 'getting-started/overview' },
						{ label: 'Installation', slug: 'getting-started/installation' },
						{ label: 'Quick Start',  slug: 'getting-started/quickstart' },
						{ label: 'License',      slug: 'getting-started/license' },
					],
				},
				{
					// The edition an installer delivers, and the first thing a new
					// reader opens. Ahead of the Simulation Guide because nobody
					// should have to read File Formats before pressing Run. The
					// Python API stays below the guide: scripting users are further
					// along.
					label: 'STEPSS GUI',
					items: [
						{ label: 'First Run',            slug: 'gui/first-run' },
						{ label: 'The Interface',        slug: 'gui/interface' },
						{ label: 'Running a Simulation', slug: 'gui/running' },
						{ label: 'Scenario File',        slug: 'gui/scenario-file' },
					],
				},
				{
					label: 'Python API',
					items: [
						{ label: 'Introduction', slug: 'python' },
						{ label: 'Installation',  slug: 'python/installation' },
						{ label: 'Examples',      slug: 'python/examples' },
						{ label: 'API Reference', slug: 'python/api-reference' },
						// Not "Power Flow (Helios)": that label belongs to the engine
						// reference under Simulation Guide. This page is the Python API.
						{ label: 'Helios Power-Flow API', slug: 'python/helios' },
					],
				},
				{
					// Flat, in workflow order: describe the network, solve the power
					// flow, then set up and run the dynamic simulation, then analyse it.
					label: 'Simulation Guide',
					items: [
						{ label: 'File Formats',        slug: 'user-guide/file-formats' },
						{ label: 'Network Modeling',    slug: 'user-guide/network' },
						{ label: 'Power Flow',          slug: 'user-guide/power-flow' },
						{ label: 'Reference Frames & Initialization', slug: 'user-guide/reference-frames' },
						{ label: 'Dynamic Data Records', slug: 'user-guide/dynamic-models' },
						{ label: 'Disturbances',        slug: 'user-guide/disturbances' },
						{ label: 'Solver Settings',     slug: 'user-guide/solver-settings' },
						{ label: 'Eigenanalysis',       slug: 'user-guide/eigenanalysis' },
					],
				},
				{
					label: 'Model Reference',
					items: [
						{ label: 'Model Index',             slug: 'models' },
						{ label: 'Synchronous Machine',     slug: 'models/synchronous-machine' },
						{ label: 'SM Parameter Conversion', slug: 'models/synchronous-machine-param-conversion' },
						{
							label: 'Exciters',
							collapsed: true,
							items: [
								{ label: 'Exciter Models', slug: 'models/exciters' },
								{ label: 'IEEE DC Exciters', slug: 'models/exciters/ieee-dc' },
								{ label: 'IEEE AC Exciters', slug: 'models/exciters/ieee-ac' },
								{ label: 'IEEE ST Exciters', slug: 'models/exciters/ieee-st' },
								{ label: 'Stabilizers and Limiters', slug: 'models/exciters/stabilizers-limiters' },
								{ label: 'Basic Exciters', slug: 'models/exciters/basic' },
								{ label: 'Generic Exciters', slug: 'models/exciters/generic' },
							],
						},
						{
							label: 'Governors',
							collapsed: true,
							items: [
								{ label: 'Governor Models', slug: 'models/governors' },
								{ label: 'Steam Turbine Governors', slug: 'models/governors/ieee-steam' },
								{ label: 'Gas Turbine Governors', slug: 'models/governors/ieee-gas' },
								{ label: 'Hydro Turbine Governors', slug: 'models/governors/ieee-hydro' },
								{ label: 'Other Governors', slug: 'models/governors/other' },
								{ label: 'Basic and Generic Governors', slug: 'models/governors/generic' },
							],
						},
						{
							label: 'Injectors',
							collapsed: true,
							items: [
								{ label: 'Injector Models',              slug: 'models/injectors' },
								{ label: 'Loads and Equivalents',        slug: 'models/injectors/loads' },
								{ label: 'Induction Machines',           slug: 'models/injectors/induction-machines' },
								{ label: 'WECC Wind and Storage',        slug: 'models/injectors/wecc' },
								{ label: 'Converter Models',             slug: 'models/injectors/converters' },
								{ label: 'Compensation and Measurement', slug: 'models/injectors/compensation-measurement' },
							],
						},
						{ label: 'Two-Port Models',         slug: 'models/two-port-models' },
						{
							label: 'Discrete Controllers',
							collapsed: true,
							items: [
								{ label: 'Discrete Controller Models', slug: 'models/discrete-controllers' },
								{ label: 'Tap Changers', slug: 'models/discrete-controllers/tap-changers' },
								{ label: 'Protection and Control', slug: 'models/discrete-controllers/protection' },
								{ label: 'Monitoring', slug: 'models/discrete-controllers/monitoring' },
							],
						},
					],
				},
				{
					label: 'Extending STEPSS',
					items: [
						{ label: 'User-Defined Models', slug: 'developer/user-models' },
						{
							label: 'CODEGEN Blocks',
							items: [
								{ label: 'Block Index',          slug: 'developer/codegen-blocks' },
								{ label: 'Algebraic & Math',     slug: 'developer/codegen-blocks/algebraic' },
								{ label: 'Transfer Functions',   slug: 'developer/codegen-blocks/transfer-functions' },
								{ label: 'Integrators',          slug: 'developer/codegen-blocks/integrators' },
								{ label: 'Controllers',          slug: 'developer/codegen-blocks/controllers' },
								{ label: 'Limiters & Switching', slug: 'developer/codegen-blocks/limiters' },
								{ label: 'Frequency Estimation', slug: 'developer/codegen-blocks/frequency' },
								{ label: 'Automata & Timers',    slug: 'developer/codegen-blocks/automata' },
								{ label: 'Functions Reference',  slug: 'developer/codegen-blocks/functions' },
							],
						},
						{ label: 'CODEGEN Model Examples', slug: 'developer/codegen-examples' },
						{ label: 'CODEGEN Studio',         slug: 'developer/cg-studio' },
					],
				},
				{
					// Ordered smallest to largest, which is also easiest to hardest.
					label: 'Test Systems',
					items: [
						{ label: 'Overview',               slug: 'test-systems' },
						{ label: '5-Bus Test System',      slug: 'test-systems/5bus' },
						{ label: 'Kundur Two-Area System', slug: 'test-systems/kundur' },
						{ label: 'Nordic Test System',     slug: 'test-systems/nordic' },
						{ label: 'GB Network',             slug: 'test-systems/gb-network' },
						{ label: 'Victorian Transmission System', slug: 'test-systems/victorian' },
					],
				},
				{
					label: 'Resources',
					items: [
						// First in Resources: the announcement list, and the page that says
						// engine reports go to stepss-docs issues, since the engine
						// repositories are private.
						{ label: 'Mailing List',  slug: 'resources/mailing-list' },
						{ label: 'Video Tutorials', slug: 'resources/videos' },
						{ label: 'Repositories',  slug: 'resources/repositories' },
						{ label: 'Releases',      slug: 'resources/releases' },
						{ label: 'Migrating to 4.00', slug: 'resources/migrating-4-00' },
						{ label: 'Publications',  slug: 'resources/references' },
						{ label: 'About',         slug: 'resources/about' },
						{ label: 'User Guide (PDF)', link: '/stepss_docs.pdf',
						  attrs: { download: true } },
					],
				},
			],
		}),
	],
});
