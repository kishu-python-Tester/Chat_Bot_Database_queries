import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich.prompt import Prompt, Confirm, IntPrompt
from rich.syntax import Syntax
from rich import box
import json
import sys
import os

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from chatbot.bot import DatabaseChatbot

class ChatbotInterface:
    def __init__(self):
        """Initialize the chatbot interface (SELECT only)"""
        self.console = Console()
        self.chatbot = DatabaseChatbot()
        self.query_history = []
        
    def start(self):
        """Start the interactive chatbot interface"""
        self.console.clear()
        self._show_welcome()
        
        while True:
            try:
                # Get user input
                query = Prompt.ask("\n[bold blue]You[/bold blue]")
                
                if query.lower() in ['quit', 'exit', 'bye']:
                    self._show_goodbye()
                    break
                elif query.lower() in ['help', '?']:
                    self._show_help()
                    continue
                elif query.lower() in ['info', 'database']:
                    self._show_database_info()
                    continue
                elif query.lower() in ['history', 'queries']:
                    self._show_query_history()
                    continue
                elif query.lower() in ['training', 'train']:
                    self._show_training_info()
                    continue
                elif query.lower() in ['refresh', 'reload']:
                    self._refresh_training_data()
                    continue
                elif query.lower() in ['switch', 'change', 'db']:
                    self._switch_database()
                    continue
                elif query.lower() in ['config', 'settings']:
                    self._show_configuration()
                    continue
                
                # Process the query
                self._process_user_query(query)
                
            except KeyboardInterrupt:
                self.console.print("\n[yellow]Interrupted by user[/yellow]")
                break
            except Exception as e:
                self.console.print(f"\n[red]Error: {e}[/red]")
    
    def _show_welcome(self):
        """Display welcome message and database info"""
        welcome_text = Text()
        welcome_text.append("🤖 Database LLM Chatbot System (SELECT Only)\n", style="bold blue")
        welcome_text.append("Ask questions in natural language and get SQL results!\n", style="green")
        welcome_text.append(f"Connected to: [bold]{self.chatbot.db_type}[/bold] database\n", style="cyan")
        welcome_text.append("Training data generated dynamically from your database schema\n", style="yellow")
        welcome_text.append("\nType 'help' for commands, 'quit' to exit", style="dim")
        
        panel = Panel(welcome_text, title="Welcome", border_style="blue", box=box.ROUNDED)
        self.console.print(panel)
        
        # Show database info
        self._show_database_info()
        
        # Show training info
        self._show_training_info()
    
    def _show_help(self):
        """Display help information"""
        help_text = """
[bold cyan]Database LLM Chatbot - SELECT Only Mode[/bold cyan]

[bold]Available Commands:[/bold]
• [green]help[/green] or [green]?[/green] - Show this help message
• [green]training[/green] or [green]train[/green] - Show training data information
• [green]external[/green] or [green]datasets[/green] - Show available external datasets
• [green]download <dataset>[/green] - Download external dataset (spider/wikisql/atis)
• [green]refresh[/green] or [green]reload[/green] - Refresh training data from database
• [green]switch[/green] - Switch to different database
• [green]config[/green] - Show current configuration
• [green]info[/green] - Show database information
• [green]quit[/green] or [green]exit[/green] - Exit the chatbot

[bold]Example Queries (SELECT Only):[/bold]
• "show me all users"
• "find products with price less than 100"
• "count total orders"
• "get user names who ordered highest total"
• "show products with category information"
• "what are tables available"

[bold]External Training Datasets:[/bold]
• [cyan]Spider:[/cyan] Complex multi-table SQL queries (10,181 examples)
• [cyan]WikiSQL:[/cyan] Single-table SQL queries (80,654 examples)  
• [cyan]ATIS:[/cyan] Flight booking domain queries (5,280 examples)

[bold]Note:[/bold] The system automatically generates training data from your database schema and integrates external datasets for better query understanding.
        """
        
        panel = Panel(help_text, title="🤖 Help", border_style="blue", box=box.ROUNDED)
        self.console.print(panel)
    
    def _show_training_info(self):
        """Show detailed training data information"""
        try:
            training_info = self.chatbot.get_training_info()
            
            # Create a rich table for training data summary
            from rich.table import Table
            from rich.panel import Panel
            
            # Main summary table
            summary_table = Table(title="📚 Training Data Summary", show_header=True, header_style="bold magenta")
            summary_table.add_column("Metric", style="cyan", no_wrap=True)
            summary_table.add_column("Value", style="green")
            
            summary_table.add_row("Total Examples", str(training_info.get("total_examples", 0)))
            summary_table.add_row("Static Examples", str(training_info.get("static_examples", 0)))
            summary_table.add_row("Dynamic Examples", str(training_info.get("dynamic_examples", 0)))
            summary_table.add_row("External Examples", str(training_info.get("external_examples", 0)))
            
            self.console.print(summary_table)
            
            # Intent distribution
            if "intent_distribution" in training_info:
                intent_table = Table(title="🎯 Intent Distribution", show_header=True, header_style="bold blue")
                intent_table.add_column("Intent", style="cyan")
                intent_table.add_column("Count", style="green")
                
                for intent, count in training_info["intent_distribution"].items():
                    intent_table.add_row(intent.title(), str(count))
                
                self.console.print(intent_table)
            
            # Source distribution
            if "source_distribution" in training_info:
                source_table = Table(title="📊 Data Sources", show_header=True, header_style="bold yellow")
                source_table.add_column("Source", style="cyan")
                source_table.add_column("Count", style="green")
                
                for source, count in training_info["source_distribution"].items():
                    source_table.add_row(source.title(), str(count))
                
                self.console.print(source_table)
            
            # Complexity distribution
            if "complexity_distribution" in training_info:
                complexity_table = Table(title="🧠 Complexity Levels", show_header=True, header_style="bold green")
                complexity_table.add_column("Level", style="cyan")
                complexity_table.add_column("Count", style="green")
                
                for level, count in training_info["complexity_distribution"].items():
                    complexity_table.add_row(level.title(), str(count))
                
                self.console.print(complexity_table)
            
            # External datasets info
            if "external_datasets" in training_info:
                external_info = training_info["external_datasets"]
                
                external_panel = Panel(
                    f"[bold]External Datasets:[/bold]\n"
                    f"• [cyan]Spider:[/cyan] {external_info.get('datasets', {}).get('spider', 0)} examples\n"
                    f"• [cyan]WikiSQL:[/cyan] {external_info.get('datasets', {}).get('wikisql', 0)} examples\n"
                    f"• [cyan]ATIS:[/cyan] {external_info.get('datasets', {}).get('atis', 0)} examples\n"
                    f"Total: {external_info.get('total_examples', 0)} external examples",
                    title="🌐 External Training Data",
                    border_style="blue"
                )
                self.console.print(external_panel)
            
            # Show some example queries
            self._show_example_queries()
            
        except Exception as e:
            self.console.print(f"[red]Error getting training info: {e}[/red]")
    
    def _show_external_datasets(self):
        """Show information about available external datasets"""
        try:
            from nlp.external_training import ExternalTrainingData
            
            external_training = ExternalTrainingData()
            dataset_info = external_training.get_dataset_info()
            
            # Create a rich table for dataset information
            from rich.table import Table
            from rich.panel import Panel
            
            dataset_table = Table(title="🌐 Available External Datasets", show_header=True, header_style="bold blue")
            dataset_table.add_column("Dataset", style="cyan", no_wrap=True)
            dataset_table.add_column("Description", style="white")
            dataset_table.add_column("URL", style="green")
            dataset_table.add_column("Status", style="yellow")
            
            for name, info in dataset_info.items():
                status = "✅ Available" if info["exists"] else "📥 Download Required"
                dataset_table.add_row(
                    name.upper(),
                    info["description"],
                    info["url"],
                    status
                )
            
            self.console.print(dataset_table)
            
            # Show sample queries from each dataset
            self.console.print("\n[bold cyan]Sample Queries from External Datasets:[/bold cyan]")
            
            external_data = external_training.get_all_external_data()
            
            for i, example in enumerate(external_data[:10]):  # Show first 10 examples
                source = example.get("source", "unknown").upper()
                complexity = example.get("complexity", "basic").title()
                query = example["nl_query"]
                
                example_panel = Panel(
                    f"[bold]{query}[/bold]\n"
                    f"Source: [cyan]{source}[/cyan] | Complexity: [green]{complexity}[/green]",
                    border_style="blue"
                )
                self.console.print(example_panel)
            
            if len(external_data) > 10:
                self.console.print(f"\n[dim]... and {len(external_data) - 10} more examples[/dim]")
            
        except Exception as e:
            self.console.print(f"[red]Error getting external dataset info: {e}[/red]")
    
    def _download_external_dataset(self, dataset_name: str):
        """Download a specific external dataset"""
        try:
            from nlp.external_training import ExternalTrainingData
            
            external_training = ExternalTrainingData()
            
            if dataset_name.lower() in ["spider", "wikisql", "atis"]:
                self.console.print(f"[yellow]Attempting to download {dataset_name} dataset...[/yellow]")
                success = external_training.download_full_dataset(dataset_name.lower())
                
                if success:
                    self.console.print(f"[green]✅ {dataset_name} dataset downloaded successfully![/green]")
                    self.console.print("[yellow]Refreshing training data...[/yellow]")
                    self.chatbot.refresh_training_data()
                else:
                    self.console.print(f"[red]❌ Failed to download {dataset_name} dataset[/red]")
                    self.console.print("[cyan]Note: Full dataset download requires manual setup. See the dataset URLs for instructions.[/cyan]")
            else:
                self.console.print(f"[red]Unknown dataset: {dataset_name}[/red]")
                self.console.print("[cyan]Available datasets: spider, wikisql, atis[/cyan]")
                
        except Exception as e:
            self.console.print(f"[red]Error downloading dataset: {e}[/red]")
    
    def _refresh_training_data(self):
        """Refresh training data from current database"""
        try:
            self.console.print("🔄 Refreshing training data from database...")
            result = self.chatbot.refresh_training_data()
            
            if "error" in result:
                self.console.print(f"[red]Error refreshing training data: {result['error']}[/red]")
            else:
                self.console.print("[green]✅ Training data refreshed successfully![/green]")
                self._show_training_info()
                
        except Exception as e:
            self.console.print(f"[red]Error refreshing training data: {e}[/red]")
    
    def _show_database_info(self):
        """Display database information"""
        try:
            info = self.chatbot.get_database_info()
            
            if "error" in info:
                self.console.print(f"[red]Error getting database info: {info['error']}[/red]")
                return
            
            # Create table for database stats
            stats_table = Table(title=f"Database: {info['database_type'].upper()}", box=box.ROUNDED)
            stats_table.add_column("Table", style="cyan", no_wrap=True)
            stats_table.add_column("Record Count", style="magenta", justify="right")
            stats_table.add_column("Columns", style="yellow", no_wrap=True)
            
            for table, count in info["tables"].items():
                columns = info.get("schemas", {}).get(table, [])
                column_names = [col[0] for col in columns[:3]]  # Show first 3 columns
                if len(columns) > 3:
                    column_names.append("...")
                columns_str = ", ".join(column_names) if column_names else "N/A"
                
                stats_table.add_row(table.title(), str(count), columns_str)
            
            self.console.print(stats_table)
            
            # Show connection info
            connection_text = Text()
            connection_text.append(f"Connection: {info.get('connection_string', 'N/A')}\n", style="dim")
            connection_text.append(f"Database Type: {info['database_type'].upper()}", style="bold")
            
            connection_panel = Panel(connection_text, title="Connection Details", border_style="yellow", box=box.ROUNDED)
            self.console.print(connection_panel)
            
            # Show sample queries
            sample_text = Text()
            sample_text.append("Sample Queries:\n", style="bold")
            for query in info["sample_queries"]:
                sample_text.append(f"• {query}\n", style="cyan")
            
            panel = Panel(sample_text, title="Try These Queries", border_style="yellow", box=box.ROUNDED)
            self.console.print(panel)
            
        except Exception as e:
            self.console.print(f"[red]Error displaying database info: {e}[/red]")
    
    def _switch_database(self):
        """Switch to a different database type"""
        try:
            available_dbs = self.chatbot.get_available_databases()
            current_db = self.chatbot.db_type
            
            self.console.print(f"\n[bold]Current Database:[/bold] {current_db.upper()}")
            self.console.print("\n[bold]Available Database Types:[/bold]")
            
            for i, db_type in enumerate(available_dbs, 1):
                marker = " → " if db_type == current_db else "   "
                self.console.print(f"{marker}{i}. {db_type.upper()}")
            
            choice = IntPrompt.ask("\nSelect database type", default=available_dbs.index(current_db) + 1)
            
            if 1 <= choice <= len(available_dbs):
                new_db_type = available_dbs[choice - 1]
                
                if new_db_type == current_db:
                    self.console.print("[yellow]Already connected to this database[/yellow]")
                    return
                
                # Confirm switch
                if Confirm.ask(f"Switch from {current_db.upper()} to {new_db_type.upper()}?"):
                    self.console.print("🔄 Switching database and generating new training data...")
                    result = self.chatbot.change_database(new_db_type)
                    
                    if "error" in result:
                        self.console.print(f"[red]Error switching database: {result['error']}[/red]")
                    else:
                        self.console.print(f"[green]✅ {result['message']}[/green]")
                        self._show_database_info()
                        self._show_training_info()
            else:
                self.console.print("[red]Invalid choice[/red]")
                
        except Exception as e:
            self.console.print(f"[red]Error switching database: {e}[/red]")
    
    def _show_configuration(self):
        """Show current configuration"""
        try:
            from config import Config
            
            config_text = Text()
            config_text.append("Current Configuration:\n", style="bold")
            config_text.append(f"Active Database: {Config.get_active_database_type().upper()}\n", style="cyan")
            
            # Show database config
            db_config = Config.get_database_config()
            config_text.append(f"Database Type: {db_config['type']}\n", style="yellow")
            
            if db_config['type'] == 'sqlite':
                config_text.append(f"Database File: {db_config['database']}\n", style="yellow")
            else:
                config_text.append(f"Host: {db_config['host']}\n", style="yellow")
                config_text.append(f"Port: {db_config['port']}\n", style="yellow")
                config_text.append(f"Database: {db_config['database']}\n", style="yellow")
                config_text.append(f"Username: {db_config['username']}\n", style="yellow")
            
            # Show NLP config
            nlp_config = Config.get_nlp_config()
            config_text.append(f"\nNLP Model: {nlp_config['spacy_model']}\n", style="green")
            config_text.append(f"Similarity Threshold: {nlp_config['similarity_threshold']}\n", style="green")
            
            # Show operation mode
            config_text.append(f"\nOperation Mode: SELECT ONLY\n", style="bold red")
            config_text.append("No INSERT, UPDATE, or DELETE operations allowed\n", style="dim")
            
            panel = Panel(config_text, title="Configuration", border_style="magenta", box=box.ROUNDED)
            self.console.print(panel)
            
        except Exception as e:
            self.console.print(f"[red]Error showing configuration: {e}[/red]")
    
    def _show_example_queries(self):
        """Show example queries with explanations"""
        examples = [
            ("show me all records from users", "Simple SELECT query to display all records"),
            ("find records with price less than 100", "SELECT with WHERE condition for filtering"),
            ("count total records in products table", "Aggregation query to count records"),
            ("show records where department equals engineering", "SELECT with WHERE condition for specific values"),
            ("get records with their category information", "JOIN query to combine related data"),
            ("show first 10 users", "SELECT with LIMIT clause"),
            ("show users ordered by name", "SELECT with ORDER BY clause")
        ]
        
        example_text = Text()
        example_text.append("Example Queries with Explanations (SELECT Only):\n", style="bold")
        
        for query, explanation in examples:
            example_text.append(f"• [cyan]{query}[/cyan]\n", style="white")
            example_text.append(f"  [dim]{explanation}[/dim]\n", style="white")
        
        panel = Panel(example_text, title="Example Queries", border_style="cyan", box=box.ROUNDED)
        self.console.print(panel)
    
    def _process_user_query(self, query):
        """Process a user query and display results"""
        # Add to history
        self.query_history.append(query)
        
        # Process with chatbot
        response = self.chatbot.process_query(query)
        
        if response["success"]:
            self._display_successful_response(response)
        else:
            self._display_error_response(response)
    
    def _display_successful_response(self, response):
        """Display successful query response"""
        # Show database type and query type
        query_info = Text()
        query_info.append(f"Database: [bold]{response['database_type'].upper()}[/bold] ", style="cyan")
        query_info.append(f"Query Type: [bold]{response['query_type'].upper()}[/bold] ", style="green")
        query_info.append(f"(confidence: {response['confidence']:.2f})", style="dim")
        
        self.console.print(query_info)
        
        # Show generated SQL
        sql_panel = Panel(
            Syntax(response['sql_query'], "sql", theme="monokai"),
            title="Generated SQL Query",
            border_style="blue"
        )
        self.console.print(sql_panel)
        
        # Show results
        self._display_select_results(response['results'])
        
        # Show suggestions if available
        if response.get('suggestions'):
            self._display_suggestions(response['suggestions'])
    
    def _display_select_results(self, results):
        """Display SELECT query results in a table"""
        if "error" in results:
            self.console.print(f"[red]Query execution error: {results['error']}[/red]")
            return
        
        if not results["rows"]:
            self.console.print("[yellow]No results found[/yellow]")
            return
        
        # Create results table
        table = Table(title=f"Query Results ({results['row_count']} rows)", box=box.ROUNDED)
        
        # Add columns
        for column in results["columns"]:
            table.add_column(column, style="cyan", no_wrap=True)
        
        # Add rows (limit to first 50 for display)
        for row in results["rows"][:50]:
            table.add_row(*[str(cell) for cell in row])
        
        if len(results["rows"]) > 50:
            table.add_row(*["..." for _ in results["columns"]])
        
        self.console.print(table)
    
    def _display_error_response(self, response):
        """Display error response"""
        error_text = Text()
        error_text.append("Query Processing Error\n", style="bold red")
        error_text.append(f"Error: {response.get('error', 'Unknown error')}\n", style="red")
        
        if response.get('query_type'):
            error_text.append(f"Query Type: {response['query_type']}\n", style="dim")
        if response.get('confidence'):
            error_text.append(f"Confidence: {response['confidence']:.2f}\n", style="dim")
        if response.get('database_type'):
            error_text.append(f"Database: {response['database_type'].upper()}\n", style="dim")
        
        panel = Panel(error_text, title="Error", border_style="red", box=box.ROUNDED)
        self.console.print(panel)
    
    def _display_suggestions(self, suggestions):
        """Display query suggestions"""
        if not suggestions:
            return
        
        suggestion_text = Text()
        suggestion_text.append("Similar queries you might want to try:\n", style="bold yellow")
        for suggestion in suggestions:
            suggestion_text.append(f"• {suggestion}\n", style="cyan")
        
        panel = Panel(suggestion_text, title="Suggestions", border_style="yellow", box=box.ROUNDED)
        self.console.print(panel)
    
    def _show_query_history(self):
        """Display query history"""
        if not self.query_history:
            self.console.print("[yellow]No queries in history[/yellow]")
            return
        
        history_text = Text()
        history_text.append("Query History:\n", style="bold")
        for i, query in enumerate(self.query_history[-10:], 1):  # Show last 10
            history_text.append(f"{i}. {query}\n", style="cyan")
        
        panel = Panel(history_text, title="Recent Queries", border_style="magenta", box=box.ROUNDED)
        self.console.print(panel)
    
    def _show_goodbye(self):
        """Display goodbye message"""
        goodbye_text = Text()
        goodbye_text.append("👋 Thanks for using the Database LLM Chatbot!\n", style="bold blue")
        goodbye_text.append(f"Connected to: {self.chatbot.db_type.upper()} database\n", style="cyan")
        goodbye_text.append("Your queries have been processed locally and securely.\n", style="green")
        goodbye_text.append("Only SELECT operations were performed - your data is safe!", style="bold green")
        
        panel = Panel(goodbye_text, title="Goodbye", border_style="blue", box=box.ROUNDED)
        self.console.print(panel) 