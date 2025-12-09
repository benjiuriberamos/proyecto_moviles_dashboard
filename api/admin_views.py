"""
Admin Views Module

Custom admin views for managing Firestore data.
Following Clean Architecture, these views use the repository pattern.
"""

from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.utils.decorators import method_decorator
from django.views import View

from api.forms import ProductForm
from domain.entities.product import Product
from infrastructure.repositories.firestore_product_repository import FirestoreProductRepository


def get_product_repository():
    """
    Factory function to get product repository instance.
    Handles Firebase initialization errors gracefully.
    """
    try:
        return FirestoreProductRepository()
    except Exception as e:
        return None, str(e)


@method_decorator(staff_member_required, name='dispatch')
class ProductListView(View):
    """
    View for listing all products from Firestore.
    """
    
    template_name = 'admin/products/list.html'
    
    def get(self, request):
        """Handle GET request to list products."""
        context = {
            'title': 'Gestión de Productos',
            'products': [],
            'error': None,
        }
        
        try:
            repo = FirestoreProductRepository()
            context['products'] = repo.get_all()
        except Exception as e:
            context['error'] = f"Error al conectar con Firebase: {str(e)}"
            messages.error(request, context['error'])
        
        return render(request, self.template_name, context)


@method_decorator(staff_member_required, name='dispatch')
class ProductCreateView(View):
    """
    View for creating a new product in Firestore.
    """
    
    template_name = 'admin/products/form.html'
    
    def get(self, request):
        """Display the create product form."""
        context = {
            'title': 'Crear Producto',
            'form': ProductForm(),
            'action': 'create',
        }
        return render(request, self.template_name, context)
    
    def post(self, request):
        """Handle product creation."""
        form = ProductForm(request.POST)
        
        if form.is_valid():
            try:
                repo = FirestoreProductRepository()
                
                product = Product(
                    name=form.cleaned_data['name'],
                    description=form.cleaned_data['description'],
                    image_url=form.cleaned_data['image_url'],
                    price=float(form.cleaned_data['price']),
                    category=form.cleaned_data['category'],
                    active=form.cleaned_data['active'],
                )
                
                repo.create(product)
                messages.success(request, f'Producto "{product.name}" creado exitosamente.')
                return redirect('admin:product_list')
                
            except Exception as e:
                messages.error(request, f'Error al crear producto: {str(e)}')
        
        context = {
            'title': 'Crear Producto',
            'form': form,
            'action': 'create',
        }
        return render(request, self.template_name, context)


@method_decorator(staff_member_required, name='dispatch')
class ProductUpdateView(View):
    """
    View for updating an existing product in Firestore.
    """
    
    template_name = 'admin/products/form.html'
    
    def get(self, request, product_id):
        """Display the edit product form."""
        try:
            repo = FirestoreProductRepository()
            product = repo.get_by_id(product_id)
            
            if not product:
                messages.error(request, 'Producto no encontrado.')
                return redirect('admin:product_list')
            
            form = ProductForm(initial={
                'name': product.name,
                'description': product.description,
                'image_url': product.image_url,
                'price': product.price,
                'category': product.category,
                'active': product.active,
            })
            
            context = {
                'title': f'Editar: {product.name}',
                'form': form,
                'product': product,
                'action': 'update',
            }
            return render(request, self.template_name, context)
            
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
            return redirect('admin:product_list')
    
    def post(self, request, product_id):
        """Handle product update."""
        form = ProductForm(request.POST)
        
        if form.is_valid():
            try:
                repo = FirestoreProductRepository()
                product = repo.get_by_id(product_id)
                
                if not product:
                    messages.error(request, 'Producto no encontrado.')
                    return redirect('admin:product_list')
                
                product.name = form.cleaned_data['name']
                product.description = form.cleaned_data['description']
                product.image_url = form.cleaned_data['image_url']
                product.price = float(form.cleaned_data['price'])
                product.category = form.cleaned_data['category']
                product.active = form.cleaned_data['active']
                
                repo.update(product)
                messages.success(request, f'Producto "{product.name}" actualizado exitosamente.')
                return redirect('admin:product_list')
                
            except Exception as e:
                messages.error(request, f'Error al actualizar producto: {str(e)}')
        
        context = {
            'title': 'Editar Producto',
            'form': form,
            'action': 'update',
        }
        return render(request, self.template_name, context)


@method_decorator(staff_member_required, name='dispatch')
class ProductDeleteView(View):
    """
    View for deleting a product from Firestore.
    """
    
    template_name = 'admin/products/delete.html'
    
    def get(self, request, product_id):
        """Display delete confirmation."""
        try:
            repo = FirestoreProductRepository()
            product = repo.get_by_id(product_id)
            
            if not product:
                messages.error(request, 'Producto no encontrado.')
                return redirect('admin:product_list')
            
            context = {
                'title': f'Eliminar: {product.name}',
                'product': product,
            }
            return render(request, self.template_name, context)
            
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
            return redirect('admin:product_list')
    
    def post(self, request, product_id):
        """Handle product deletion."""
        try:
            repo = FirestoreProductRepository()
            product = repo.get_by_id(product_id)
            
            if not product:
                messages.error(request, 'Producto no encontrado.')
                return redirect('admin:product_list')
            
            product_name = product.name
            repo.delete(product_id)
            messages.success(request, f'Producto "{product_name}" eliminado exitosamente.')
            
        except Exception as e:
            messages.error(request, f'Error al eliminar producto: {str(e)}')
        
        return redirect('admin:product_list')


@method_decorator(staff_member_required, name='dispatch')
class ProductDetailView(View):
    """
    View for displaying product details.
    """
    
    template_name = 'admin/products/detail.html'
    
    def get(self, request, product_id):
        """Display product details."""
        try:
            repo = FirestoreProductRepository()
            product = repo.get_by_id(product_id)
            
            if not product:
                messages.error(request, 'Producto no encontrado.')
                return redirect('admin:product_list')
            
            context = {
                'title': product.name,
                'product': product,
            }
            return render(request, self.template_name, context)
            
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
            return redirect('admin:product_list')

