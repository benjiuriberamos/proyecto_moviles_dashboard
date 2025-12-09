"""
Base Use Case Module

Defines the abstract use case interface following Clean Architecture.
Use cases encapsulate and implement all of the business logic of the application.
"""

from abc import ABC, abstractmethod
from typing import Generic, TypeVar

InputType = TypeVar('InputType')
OutputType = TypeVar('OutputType')


class BaseUseCase(ABC, Generic[InputType, OutputType]):
    """
    Abstract base class for all use cases.
    
    Use cases represent the business logic of the application and follow
    the Single Responsibility Principle - each use case handles one
    specific business operation.
    
    Generic types:
        InputType: The type of input the use case receives
        OutputType: The type of output the use case produces
    """
    
    @abstractmethod
    def execute(self, input_data: InputType) -> OutputType:
        """
        Execute the use case with the given input.
        
        Args:
            input_data: The input data required for the use case
            
        Returns:
            OutputType: The result of the use case execution
        """
        pass

