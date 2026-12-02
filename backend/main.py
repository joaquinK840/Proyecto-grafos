from fastapi import FastAPI

if __package__:
    from .controllers.error_handler import register_exception_handlers
    from .controllers.elevated_graph_controller import router as elevated_graph_router
    from .controllers.graph_controller import router as graph_router
    from .controllers.scenario_controller import router as scenario_router
else:
    from controllers.error_handler import register_exception_handlers
    from controllers.elevated_graph_controller import router as elevated_graph_router
    from controllers.graph_controller import router as graph_router
    from controllers.scenario_controller import router as scenario_router


app = FastAPI(
    title="API de grafos",
    description="API en memoria para cargar escenarios y consultar los grafos GE y GM.",
    version="1.0.0",
)

register_exception_handlers(app)
app.include_router(scenario_router)
app.include_router(elevated_graph_router)
app.include_router(graph_router)
